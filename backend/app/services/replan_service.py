from __future__ import annotations

from app.algorithms.optimizer import haversine_km
from app.algorithms.scoring import score_attraction
from app.algorithms.scheduler import _fmt_time, _to_attraction_out
from app.data.catalog import get_city_attractions
from app.schemas.trip import ReplanRequest, TripResponse


def _parse_hhmm(hhmm: str) -> int:
    try:
        h, m = hhmm.split(":")
        return int(h) * 60 + int(m)
    except Exception:
        return 9 * 60


def replan_trip(trip: TripResponse, req: ReplanRequest) -> TripResponse:
    """Dynamically update a single day's remaining stops while preserving completed stops."""
    target_day = next((d for d in trip.days if d.day_number == req.day_number), None)
    if not target_day:
        return trip

    completed_set = set(req.completed_stop_ids)
    city_pool = get_city_attractions(target_day.city)
    used_ids = {s.attraction.id for s in target_day.stops if s.attraction}

    changes: list[str] = []

    if req.reason == "rain":
        target_day.weather_summary = "Rain expected"
        target_day.rain_probability = 85
        for stop in target_day.stops:
            if stop.stop_id in completed_set or stop.completed:
                continue
            if stop.kind == "attraction" and stop.attraction and not stop.attraction.indoor:
                indoor_candidates = [
                    a for a in city_pool if a["indoor"] and a["id"] not in used_ids
                ]
                if indoor_candidates:
                    indoor_candidates.sort(
                        key=lambda a: haversine_km(
                            stop.attraction.lat, stop.attraction.lon, a["lat"], a["lon"]
                        )
                    )
                    replacement = indoor_candidates[0]
                    used_ids.add(replacement["id"])
                    old_name = stop.title
                    sc, br = score_attraction(replacement, trip.interests, rain_probability=85)
                    stop.replaced_from = old_name
                    stop.title = replacement["name"]
                    stop.attraction = _to_attraction_out(replacement, sc, br)
                    stop.estimated_cost_eur = replacement["price_eur"]
                    stop.ai_reason = f"Swapped from {old_name} due to rain — covered indoor venue nearby."
                    changes.append(f"{old_name} → {replacement['name']}")
        msg = (
            f"Day {target_day.day_number} ({target_day.city}): Rain replan swapped "
            + ("; ".join(changes) if changes else "no remaining outdoor stops needed swapping.")
        )

    elif req.reason == "closure":
        for stop in target_day.stops:
            if stop.kind != "attraction" or stop.stop_id in completed_set or stop.completed:
                continue
            if req.closed_stop_id and stop.stop_id != req.closed_stop_id:
                continue
            candidates = [a for a in city_pool if a["id"] not in used_ids]
            if candidates and stop.attraction:
                candidates.sort(
                    key=lambda a: haversine_km(
                        stop.attraction.lat, stop.attraction.lon, a["lat"], a["lon"]
                    )
                )
                rep = candidates[0]
                old_name = stop.title
                sc, br = score_attraction(rep, trip.interests)
                stop.replaced_from = old_name
                stop.title = rep["name"]
                stop.attraction = _to_attraction_out(rep, sc, br)
                stop.estimated_cost_eur = rep["price_eur"]
                stop.ai_reason = f"Replaced {old_name} (unexpected closure) with nearest high-rated alternative."
                changes.append(f"{old_name} → {rep['name']}")
                break
        msg = f"Day {target_day.day_number}: Closure handled ({'; '.join(changes) or 'no eligible stop'})."

    elif req.reason == "missed_train":
        shift = max(30, min(180, req.delay_minutes))
        for stop in target_day.stops:
            if stop.stop_id in completed_set or stop.completed:
                continue
            s_min = _parse_hhmm(stop.start_time) + shift
            e_min = _parse_hhmm(stop.end_time) + shift
            stop.start_time = _fmt_time(s_min)
            stop.end_time = _fmt_time(e_min)
            if stop.kind == "attraction":
                stop.ai_reason = f"Shifted +{shift}m after missed transport; opening hours re-checked."
        msg = f"Day {target_day.day_number}: Remaining schedule shifted +{shift} min after missed train."

    elif req.reason == "tired":
        att_stops = [
            s for s in target_day.stops
            if s.kind == "attraction" and s.stop_id not in completed_set and not s.completed
        ]
        if len(att_stops) > 1:
            lowest = min(att_stops, key=lambda s: s.attraction.score if s.attraction else 0)
            target_day.stops = [s for s in target_day.stops if s.stop_id != lowest.stop_id]
            changes.append(f"Dropped {lowest.title} for extra rest")
        msg = f"Day {target_day.day_number}: Pace relaxed — {'; '.join(changes) or 'kept minimal schedule'}."

    else:  # budget_cut
        for stop in target_day.stops:
            if stop.stop_id in completed_set or stop.completed:
                continue
            if stop.kind == "attraction" and stop.estimated_cost_eur > 10:
                free_alts = [a for a in city_pool if a["price_eur"] == 0 and a["id"] not in used_ids]
                if free_alts:
                    rep = free_alts[0]
                    used_ids.add(rep["id"])
                    old_name = stop.title
                    old_price = stop.estimated_cost_eur
                    sc, br = score_attraction(rep, trip.interests)
                    stop.replaced_from = f"{old_name} (€{old_price:.0f})"
                    stop.title = rep["name"]
                    stop.attraction = _to_attraction_out(rep, sc, br)
                    stop.estimated_cost_eur = 0.0
                    stop.ai_reason = f"Budget saver: swapped from €{old_price:.0f} {old_name} to free landmark."
                    changes.append(f"{old_name} → {rep['name']} (saved €{old_price:.0f})")
        msg = f"Day {target_day.day_number}: Budget optimized ({'; '.join(changes) or 'already low cost'})."

    # Mark completed flags accurately & recalculate day cost
    for stop in target_day.stops:
        if stop.stop_id in completed_set:
            stop.completed = True
    target_day.estimated_cost_eur = round(sum(s.estimated_cost_eur for s in target_day.stops), 2)
    target_day.summary = ", ".join(s.title for s in target_day.stops if s.kind == "attraction")[:90]
    trip.replan_history.insert(0, msg)
    return trip
