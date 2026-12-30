from __future__ import annotations

import uuid
from datetime import datetime, timedelta

from app.algorithms.optimizer import (
    cluster_attractions_for_days,
    estimate_travel,
    haversine_km,
    nearest_neighbor_2opt,
)
from app.algorithms.scoring import crowd_label, estimate_crowd, score_attraction
from app.data.catalog import ATTRACTIONS, CITIES, get_city_attractions, get_city_info
from app.schemas.trip import (
    AttractionOut,
    DayPlan,
    DestinationInput,
    FlightLeg,
    ScheduledStop,
    TransferLeg,
    TripGenerateRequest,
    TripResponse,
)
from app.services.budget_service import build_trip_budget
from app.services.weather_service import SEASONAL_FALLBACK

PACE_STOPS_PER_DAY = {
    "relaxed": 3,
    "balanced": 4,
    "packed": 5,
}


def _fmt_time(total_minutes: int) -> str:
    h = (total_minutes // 60) % 24
    m = total_minutes % 60
    return f"{h:02d}:{m:02d}"


def _to_attraction_out(raw: dict, score: float, breakdown: dict[str, float]) -> AttractionOut:
    return AttractionOut(
        id=raw["id"],
        city=raw["city"],
        country=raw["country"],
        name=raw["name"],
        category=raw["category"],
        tags=raw["tags"],
        lat=raw["lat"],
        lon=raw["lon"],
        rating=raw["rating"],
        popularity=raw["popularity"],
        price_eur=raw["price_eur"],
        visit_minutes=raw["visit_minutes"],
        opening_hour=raw["opening_hour"],
        closing_hour=raw["closing_hour"],
        indoor=raw["indoor"],
        accessibility=raw["accessibility"],
        description=raw["description"],
        queue_minutes=raw["queue_minutes"],
        image_hint=raw["image_hint"],
        score=score,
        score_breakdown=breakdown,
    )


def _select_ai_destinations(req: TripGenerateRequest) -> list[DestinationInput]:
    """Select an optimal multi-city sequence based on origin, days, interests, and budget."""
    days_left = max(1, req.duration_days)
    origin_info = get_city_info(req.origin)
    origin_key = origin_info["name"]

    if days_left <= 1:
        return [DestinationInput(city=origin_key, days=1)]

    # Candidate ordering weighted by proximity and budget friendliness
    scored_cities = []
    for key, info in CITIES.items():
        if info["name"] == origin_key:
            continue
        dist = haversine_km(origin_info["lat"], origin_info["lon"], info["lat"], info["lon"])
        # Bonus if alpine/nature requested
        interest_bonus = 0.0
        lower_interests = {i.lower() for i in req.interests}
        if ("nature" in lower_interests or "adventure" in lower_interests) and info["name"] in ("Chamonix", "Zurich"):
            interest_bonus = 220.0
        if "food" in lower_interests and info["name"] in ("Milan", "Rome"):
            interest_bonus = 180.0
        if "museums" in lower_interests and info["name"] in ("Amsterdam", "Rome", "Milan"):
            interest_bonus = 150.0
        budget_penalty = max(0.0, info["avg_hotel"] - req.budget_per_person / max(1, days_left)) * 4.0
        scored_cities.append((dist - interest_bonus + budget_penalty, info["name"]))

    scored_cities.sort(key=lambda x: x[0])

    if days_left == 2:
        return [DestinationInput(city=origin_key, days=2)]
    if days_left <= 4:
        return [
            DestinationInput(city=origin_key, days=2),
            DestinationInput(city=scored_cities[0][1], days=days_left - 2),
        ]
    # Classic 3-city route
    d1 = max(2, days_left // 2)
    d2 = max(1, (days_left - d1) // 2 + (days_left - d1) % 2)
    d3 = max(1, days_left - d1 - d2)
    return [
        DestinationInput(city=origin_key, days=d1),
        DestinationInput(city=scored_cities[0][1], days=d2),
        DestinationInput(city=scored_cities[1][1], days=d3),
    ]


def _resolve_destinations(req: TripGenerateRequest) -> list[DestinationInput]:
    if req.planning_mode == "nearby":
        # Pick nearest city if lat/lon provided
        if req.origin_lat is not None and req.origin_lon is not None:
            nearest = min(
                CITIES.values(),
                key=lambda c: haversine_km(req.origin_lat, req.origin_lon, c["lat"], c["lon"]),
            )
            return [DestinationInput(city=nearest["name"], days=1)]
        return [DestinationInput(city=get_city_info(req.origin)["name"], days=1)]

    if req.planning_mode == "ai_selected" or not req.destinations:
        return _select_ai_destinations(req)

    return [
        DestinationInput(
            city=d.city,
            country=d.country,
            lat=d.lat,
            lon=d.lon,
            days=d.days,
        )
        for d in req.destinations
    ]


def _find_alternatives(chosen: dict, pool: list[dict], used_ids: set[str], limit: int = 2) -> list[AttractionOut]:
    candidates = [a for a in pool if a["id"] not in used_ids and a["id"] != chosen["id"]]
    # Prefer indoor alternatives when chosen is outdoor, else nearest
    candidates.sort(
        key=lambda a: (
            0 if (not chosen["indoor"] and a["indoor"]) else 1,
            haversine_km(chosen["lat"], chosen["lon"], a["lat"], a["lon"]),
        )
    )
    out = []
    for c in candidates[:limit]:
        s, b = score_attraction(c, c["tags"], distance_km=1.2)
        out.append(_to_attraction_out(c, s, b))
    return out


def generate_trip(req: TripGenerateRequest) -> TripResponse:
    destinations = _resolve_destinations(req)
    total_days = sum(d.days for d in destinations)
    try:
        start_dt = datetime.strptime(req.departure_date, "%Y-%m-%d")
    except ValueError:
        start_dt = datetime(2027, 1, 15)

    budget_per_day = req.budget_per_person / max(1, total_days)
    max_stops = PACE_STOPS_PER_DAY.get(req.pace, 4)
    if req.planning_mode == "nearby":
        max_stops = max(2, min(6, req.available_hours // 2))

    day_plans: list[DayPlan] = []
    flight_legs: list[FlightLeg] = []
    total_trip_km = 0.0
    total_ticket_pp = 0.0
    total_intercity_pp = 0.0
    hotel_avgs: list[float] = []
    food_avgs: list[float] = []

    day_counter = 1
    prev_city_info: dict | None = None

    for dest in destinations:
        city_info = get_city_info(dest.city, lat=dest.lat, lon=dest.lon, country=dest.country)
        city_name = city_info["name"]
        country = city_info["country"]
        hotel_avgs.extend([city_info["avg_hotel"]] * dest.days)
        food_avgs.extend([city_info["avg_food"]] * dest.days)

        temp_c, weather_sum, rain_prob = SEASONAL_FALLBACK.get(city_name.lower(), (16.0, "Partly cloudy", 20))
        city_pool = get_city_attractions(city_name, city_info=city_info)

        # Score all attractions in city
        scored_pool = []
        for att in city_pool:
            dist_from_center = haversine_km(city_info["lat"], city_info["lon"], att["lat"], att["lon"])
            sc, br = score_attraction(
                att,
                interests=req.interests,
                distance_km=dist_from_center,
                budget_per_day=budget_per_day,
                rain_probability=rain_prob,
                hour=10,
                weekend=False,
            )
            scored_pool.append((sc, br, att))
        scored_pool.sort(key=lambda x: x[0], reverse=True)

        # Take top attractions needed across allocated days
        needed = min(len(scored_pool), dest.days * max_stops)
        selected_raw = [x[2] for x in scored_pool[:needed]]
        score_map = {x[2]["id"]: (x[0], x[1]) for x in scored_pool}

        clusters = cluster_attractions_for_days(selected_raw, dest.days)
        used_in_city = {a["id"] for a in selected_raw}

        for local_day_idx, cluster in enumerate(clusters):
            cur_date = start_dt + timedelta(days=day_counter - 1)
            weekend = cur_date.weekday() >= 5
            ordered = nearest_neighbor_2opt(cluster)

            stops: list[ScheduledStop] = []
            day_dist_km = 0.0
            day_cost_pp = 0.0
            cur_min = 9 * 60 if (prev_city_info and local_day_idx == 0) else 8 * 60 + 30

            # Intercity transfer leg when moving to a new city
            if prev_city_info and local_day_idx == 0:
                crow_ic = haversine_km(
                    prev_city_info["lat"], prev_city_info["lon"], city_info["lat"], city_info["lon"]
                )
                if req.transport_mode == "flight" or (req.transport_mode == "mixed" and crow_ic > 550):
                    leg_mode = "flight"
                elif req.transport_mode == "car":
                    leg_mode = "car"
                elif req.transport_mode == "motorcycle":
                    leg_mode = "motorcycle"
                else:
                    leg_mode = "train"
                ic_km, ic_mins, ic_cost = estimate_travel(
                    prev_city_info["lat"],
                    prev_city_info["lon"],
                    city_info["lat"],
                    city_info["lon"],
                    mode=leg_mode,
                    intercity=True,
                )
                day_dist_km += ic_km
                total_intercity_pp += ic_cost
                day_cost_pp += ic_cost
                # Cap very long transfers visually so same-day sightseeing still fits
                sched_mins = min(ic_mins, 180)
                if leg_mode == "flight":
                    flight_legs.append(
                        FlightLeg(
                            flight_id=f"fl-{day_counter}-{len(flight_legs) + 1}",
                            origin=prev_city_info["name"],
                            destination=city_name,
                            airline="Estimated Direct Flight",
                            departure_date=cur_date.strftime("%Y-%m-%d"),
                            departure_time=_fmt_time(cur_min),
                            arrival_time=_fmt_time(cur_min + ic_mins),
                            distance_km=round(ic_km, 1),
                            duration_minutes=ic_mins,
                            price_eur=round(ic_cost, 2),
                            notes="Auto-suggested long-haul flight leg. Edit or replace with your booked flight.",
                        )
                    )
                stops.append(
                    ScheduledStop(
                        stop_id=f"d{day_counter}-transfer",
                        kind="transfer_city",
                        title=(
                            f"✈️ Flight: {prev_city_info['name']} → {city_name}"
                            if leg_mode == "flight"
                            else f"Transfer: {prev_city_info['name']} → {city_name}"
                        ),
                        start_time=_fmt_time(cur_min),
                        end_time=_fmt_time(cur_min + sched_mins),
                        duration_minutes=ic_mins,
                        crowd_score=35,
                        crowd_label="Moderate",
                        estimated_cost_eur=round(ic_cost, 2),
                        ai_reason=f"Direct {leg_mode} corridor minimizing transfer overhead ({ic_km:.0f} km).",
                    )
                )
                cur_min += sched_mins + 20

            lunch_added = False
            prev_att: dict | None = None

            for idx, att in enumerate(ordered):
                transfer_leg: TransferLeg | None = None
                if prev_att is not None:
                    t_km, t_mins, t_cost = estimate_travel(
                        prev_att["lat"], prev_att["lon"], att["lat"], att["lon"], mode=req.transport_mode, intercity=False
                    )
                    day_dist_km += t_km
                    day_cost_pp += t_cost
                    mode_lbl = (
                        "Walking"
                        if (req.transport_mode == "mixed" and t_km <= 1.8)
                        else ("Metro / Tram" if req.transport_mode == "mixed" else req.transport_mode.title())
                    )
                    transfer_leg = TransferLeg(
                        from_name=prev_att["name"],
                        to_name=att["name"],
                        mode=mode_lbl,
                        distance_km=t_km,
                        duration_minutes=t_mins,
                        cost_eur=round(t_cost, 2),
                        notes="Optimized 2-opt shortest hop",
                    )
                    cur_min += t_mins

                # Insert lunch break around midday
                if not lunch_added and cur_min >= 12 * 60:
                    meal_cost = round(city_info["avg_food"] * 0.55, 2)
                    day_cost_pp += meal_cost
                    stops.append(
                        ScheduledStop(
                            stop_id=f"d{day_counter}-lunch",
                            kind="meal",
                            title=f"Local lunch in {city_name}",
                            start_time=_fmt_time(cur_min),
                            end_time=_fmt_time(cur_min + 60),
                            duration_minutes=60,
                            crowd_score=55,
                            crowd_label="Moderate",
                            estimated_cost_eur=meal_cost,
                            ai_reason=f"Midday rest near your route to recharge; estimated €{meal_cost:.0f}/person.",
                        )
                    )
                    cur_min += 75
                    lunch_added = True

                sc, br = score_map.get(att["id"], score_attraction(att, req.interests))
                hour_now = (cur_min // 60) % 24
                c_score = estimate_crowd(hour_now, weekend=weekend, popularity=att["popularity"])
                c_lbl = crowd_label(c_score)
                visit_dur = att["visit_minutes"]
                if req.pace == "relaxed":
                    visit_dur = int(visit_dur * 1.15)
                elif req.pace == "packed":
                    visit_dur = max(40, int(visit_dur * 0.85))

                matched_tags = [t for t in att["tags"] if t.lower() in {i.lower() for i in req.interests}]
                reason_bits = []
                if matched_tags:
                    reason_bits.append(f"matches your {', '.join(matched_tags)} interest")
                reason_bits.append(f"score {sc:.0f}/100")
                if c_lbl == "Low":
                    reason_bits.append("scheduled in a quieter window")
                elif not att["indoor"] and rain_prob >= 40:
                    reason_bits.append("bring a light umbrella")

                att_out = _to_attraction_out(att, sc, br)
                alts = _find_alternatives(att, city_pool, used_in_city, limit=2)
                total_ticket_pp += att["price_eur"]
                day_cost_pp += att["price_eur"]

                stops.append(
                    ScheduledStop(
                        stop_id=f"d{day_counter}-s{idx + 1}",
                        kind="attraction",
                        title=att["name"],
                        start_time=_fmt_time(cur_min),
                        end_time=_fmt_time(cur_min + visit_dur),
                        duration_minutes=visit_dur,
                        crowd_score=c_score,
                        crowd_label=c_lbl,
                        estimated_cost_eur=att["price_eur"],
                        ai_reason=" · ".join(reason_bits).capitalize() + ".",
                        attraction=att_out,
                        transfer_before=transfer_leg,
                        alternatives=alts,
                    )
                )
                cur_min += visit_dur
                prev_att = att

            total_trip_km += day_dist_km
            top_names = [s.title for s in stops if s.kind == "attraction"][:3]
            day_summary = ", ".join(top_names) if top_names else f"Explore {city_name}"

            day_plans.append(
                DayPlan(
                    day_number=day_counter,
                    date=cur_date.strftime("%Y-%m-%d"),
                    city=city_name,
                    country=country,
                    summary=day_summary,
                    transport_mode=req.transport_mode,
                    total_distance_km=round(day_dist_km, 1),
                    estimated_cost_eur=round(day_cost_pp, 2),
                    weather_summary=weather_sum,
                    temperature_c=temp_c,
                    rain_probability=rain_prob,
                    stops=stops,
                )
            )
            day_counter += 1

        prev_city_info = city_info

    unique_cities = list(dict.fromkeys(d.city for d in day_plans))
    unique_countries = list(dict.fromkeys(d.country for d in day_plans))

    budget = build_trip_budget(
        duration_days=len(day_plans),
        travellers=req.travellers,
        transport_mode=req.transport_mode,
        total_distance_km=total_trip_km,
        ticket_sum_per_person=total_ticket_pp,
        intercity_cost_per_person=total_intercity_pp,
        city_avg_hotels=hotel_avgs,
        city_avg_foods=food_avgs,
        budget_target_per_person=req.budget_per_person,
    )

    title = (
        f"One-Day {unique_cities[0]} Explorer"
        if len(day_plans) == 1
        else f"{len(day_plans)}-day {', '.join(unique_cities[:3])} Adventure"
    )
    subtitle = f"{len(unique_cities)} {'city' if len(unique_cities) == 1 else 'cities'} · {len(unique_countries)} {'country' if len(unique_countries) == 1 else 'countries'} · {req.transport_mode.title()} itinerary"
    ai_overview = (
        f"Optimized using weighted attraction scoring (rating, interest match, proximity, affordability, crowd penalty & weather suitability), "
        f"geographic day clustering, and Nearest Neighbor + 2-opt routing. "
        f"Total estimated route distance is {total_trip_km:.1f} km across {len(day_plans)} day(s)."
    )

    return TripResponse(
        id=str(uuid.uuid4())[:8],
        title=title,
        subtitle=subtitle,
        planning_mode=req.planning_mode,
        origin=get_city_info(req.origin)["name"],
        departure_date=start_dt.strftime("%Y-%m-%d"),
        duration_days=len(day_plans),
        travellers=req.travellers,
        transport_mode=req.transport_mode,
        pace=req.pace,
        budget_per_person=req.budget_per_person,
        interests=req.interests,
        cities=unique_cities,
        countries=unique_countries,
        total_distance_km=round(total_trip_km, 1),
        budget=budget,
        days=day_plans,
        flights=flight_legs,
        ai_overview=ai_overview,
    )
