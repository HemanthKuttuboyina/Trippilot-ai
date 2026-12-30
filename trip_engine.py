from __future__ import annotations

import asyncio
import sys
import uuid
from datetime import datetime, timedelta
from pathlib import Path

import httpx
import streamlit as st

# Make backend/app importable cleanly
BACKEND_DIR = Path(__file__).resolve().parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.algorithms.optimizer import compare_transport_modes, estimate_travel, haversine_km
from app.algorithms.scheduler import generate_trip
from app.data.adventures import (
    ADVENTURE_CATALOG,
    FX_RATES_FROM_EUR,
    build_custom_adventure,
    fmt_money,
    get_country_time_rec,
    get_recommended_stay,
)
from app.data.catalog import CITIES, GLOBAL_HUBS, get_city_info
from app.data.countries import get_country_stops, list_supported_countries
from app.schemas.trip import (
    AttractionOut,
    BudgetBreakdown,
    DayPlan,
    DestinationInput,
    FlightLeg,
    ScheduledStop,
    TripGenerateRequest,
    TripResponse,
)
from app.services.weather_service import get_weather_forecast


@st.cache_data(ttl=1800)
def geocode_search(query: str) -> list[dict]:
    """Search any city or country worldwide via OpenStreetMap Nominatim with global fallback."""
    q = (query or "").strip()
    if len(q) < 2:
        return []
    results: list[dict] = []
    try:
        url = f"https://nominatim.openstreetmap.org/search?format=json&addressdetails=1&limit=6&accept-language=en&q={q}"
        with httpx.Client(timeout=4.0, headers={"User-Agent": "TripPilotAI-Python/1.0"}) as client:
            resp = client.get(url)
            if resp.status_code == 200:
                for item in resp.json():
                    addr = item.get("address", {})
                    name = (
                        addr.get("city")
                        or addr.get("town")
                        or addr.get("village")
                        or addr.get("state")
                        or item.get("display_name", "").split(",")[0]
                    )
                    country = addr.get("country", "Global")
                    results.append(
                        {
                            "name": name,
                            "country": country,
                            "lat": round(float(item["lat"]), 5),
                            "lon": round(float(item["lon"]), 5),
                        }
                    )
    except Exception:
        pass

    if not results:
        ql = q.lower()
        for c in list(CITIES.values()) + GLOBAL_HUBS:
            if ql in c["name"].lower() or ql in c["country"].lower():
                results.append(
                    {"name": c["name"], "country": c["country"], "lat": c["lat"], "lon": c["lon"]}
                )
    return results[:6]


@st.cache_data(ttl=900)
def fetch_city_weather(city: str, lat: float, lon: float) -> dict:
    """Fetch live Open-Meteo weather with graceful fallback."""
    try:
        return asyncio.run(get_weather_forecast(city, lat, lon))
    except Exception:
        return {"city": city, "temperature_c": 22.0, "rain_probability": 20, "summary": "Partly cloudy"}


def format_duration(minutes: int) -> str:
    if minutes >= 60:
        return f"{minutes // 60}h {minutes % 60:02d}m"
    return f"{minutes}m"


def build_travel_advice(city: str, leg_km: float, crow_km: float, mode: str) -> str:
    st_low = city.lower()
    is_island = st_low in ("naha", "palermo", "koh samui", "phuket", "panaji")
    is_mountain = st_low in (
        "shimla", "gangtok", "itanagar", "kohima", "imphal", "aizawl", "shillong", "chamonix", "hakone", "dehradun"
    )
    if is_island and crow_km > 200:
        return (
            f"Bus/train cannot cross the sea to {city}. "
            f"Recommended: take a domestic flight (~{max(2, int(crow_km / 780) + 2)}h total) or ferry from the nearest port."
        )
    if is_mountain:
        return (
            f"Direct trains may stop at the foothills near {city}. "
            f"If no bus/train reaches directly: take a train to the nearest hub, then shared taxi, rental car, or regional bus."
        )
    if crow_km > 700:
        return (
            f"Long leg ({leg_km:.0f} km). Train/bus takes {max(8, int(crow_km / 65))}h+. "
            f"Backup: book a direct flight (~{max(2, int(crow_km / 780) + 2)}h total) or add an overnight stop halfway."
        )
    if crow_km > 300:
        return (
            f"Good for train, highway bus, or self-drive ({leg_km:.0f} km). "
            f"If sold out: switch to an express bus, carpool/rental car, or short regional flight."
        )
    return (
        f"Short hop ({leg_km:.0f} km) — easy by local train, bus, or car. "
        f"Backup: taxi, rideshare, or rental car/bike."
    )


def build_daily_plan(city: str, todo_items: list[str], stay_days: int) -> list[dict]:
    shown = min(stay_days, 7)
    plan = []
    for i in range(shown):
        main = todo_items[i % len(todo_items)] if todo_items else f"Explore {city}"
        alt = todo_items[(i + 1) % len(todo_items)] if len(todo_items) > 1 else "Local neighborhood cafés"
        plan.append(
            {
                "Day": f"Day {i + 1}",
                "Morning (08:30)": main,
                "Midday (12:30)": "Local lunch & indoor/shaded rest",
                "Afternoon (14:30)": alt if i % 2 == 0 else "Adventure activity or museum",
                "Evening (18:00)": "Sunset viewpoint, dinner & walk",
            }
        )
    return plan


def build_flexible_trip(
    country: str,
    start_city: str,
    duration_value: int,
    duration_unit: str,
    transport_mode: str,
    departure_date: str,
    travellers: int,
) -> TripResponse:
    if duration_unit == "years":
        total_days = duration_value * 365
    elif duration_unit == "months":
        total_days = duration_value * 30
    else:
        total_days = max(1, duration_value)

    try:
        cur_dt = datetime.strptime(departure_date, "%Y-%m-%d")
    except Exception:
        cur_dt = datetime(2027, 1, 15)

    pool = list(get_country_stops(country))
    if not pool:
        geo = geocode_search(country)
        if geo:
            g = geo[0]
            pool = [{"state": g["country"], "city": g["name"], "lat": g["lat"], "lon": g["lon"], "highlight": f"Explore {g['name']} highlights"}]
            if start_city and start_city.lower() != g["name"].lower():
                sg = geocode_search(start_city)
                if sg:
                    s0 = sg[0]
                    pool.insert(0, {"state": s0["country"], "city": s0["name"], "lat": s0["lat"], "lon": s0["lon"], "highlight": f"Starting point: {s0['name']}"})
        else:
            info = get_city_info(start_city or country)
            pool = [{"state": country.title(), "city": info["name"], "lat": info["lat"], "lon": info["lon"], "highlight": f"Flexible base in {info['name']}"}]

    start_idx = 0
    if start_city:
        sc = start_city.lower()
        for i, st_item in enumerate(pool):
            if sc in st_item["city"].lower() or sc in st_item["state"].lower():
                start_idx = i
                break

    remaining = list(pool)
    ordered = [remaining.pop(start_idx)]
    while remaining:
        last = ordered[-1]
        nxt_idx = min(
            range(len(remaining)),
            key=lambda i: haversine_km(last["lat"], last["lon"], remaining[i]["lat"], remaining[i]["lon"]),
        )
        ordered.append(remaining.pop(nxt_idx))

    num_stops = len(ordered)
    base_days = max(1, total_days // num_stops)
    extra_days = max(0, total_days - base_days * num_stops) if total_days >= num_stops else 0

    day_plans: list[DayPlan] = []
    flight_legs: list[FlightLeg] = []
    total_km = 0.0
    total_transport = 0.0
    day_cursor = 0

    for idx, stop_info in enumerate(ordered):
        alloc_days = base_days + (1 if idx < extra_days else 0)
        leg_km, leg_mins, leg_cost, advice = 0.0, 0, 0.0, ""
        prev_name = None
        if idx > 0:
            prev = ordered[idx - 1]
            prev_name = prev["city"]
            crow = haversine_km(prev["lat"], prev["lon"], stop_info["lat"], stop_info["lon"])
            leg_mode = "flight" if (transport_mode == "flight" or (transport_mode == "mixed" and crow > 650)) else transport_mode
            leg_km, leg_mins, leg_cost = estimate_travel(
                prev["lat"], prev["lon"], stop_info["lat"], stop_info["lon"], mode=leg_mode, intercity=True
            )
            total_km += leg_km
            total_transport += leg_cost
            advice = build_travel_advice(stop_info["city"], leg_km, crow, leg_mode)
            if leg_mode == "flight":
                flight_legs.append(
                    FlightLeg(
                        flight_id=f"py-fl-{idx}",
                        origin=prev["city"],
                        destination=stop_info["city"],
                        airline="Estimated Flight",
                        departure_date=(cur_dt + timedelta(days=day_cursor)).strftime("%Y-%m-%d"),
                        departure_time="08:30",
                        arrival_time="11:30",
                        distance_km=round(leg_km, 1),
                        duration_minutes=leg_mins,
                        price_eur=round(leg_cost, 2),
                        notes=f"{prev['state']} → {stop_info['state']}",
                    )
                )

        raw_h = [h.strip() for h in stop_info["highlight"].replace(" & ", ", ").split(",") if h.strip()]
        todo = [
            f"Explore {raw_h[0]}" if len(raw_h) >= 1 else f"Explore {stop_info['city']} center",
            f"Visit {raw_h[1]}" if len(raw_h) >= 2 else "Try local street food & markets",
            f"Enjoy {raw_h[2]}" if len(raw_h) >= 3 else "Sunset viewpoint & relaxed walk",
        ]
        if alloc_days >= 3:
            todo.append(f"Take a day trip around {stop_info['state']}")

        why_days = (
            f"1 day fits your short schedule: enough for the top highlight in {stop_info['city']}."
            if alloc_days == 1
            else f"{alloc_days} days matches your {duration_value}-{duration_unit} pace with time to arrive, explore calmly, and enjoy local food."
        )

        att = AttractionOut(
            id=f"py-{idx + 1}",
            city=stop_info["city"],
            country=country.title(),
            name=f"{stop_info['city']} ({stop_info['state']})",
            category=f"{alloc_days} day{'s' if alloc_days != 1 else ''}",
            tags=["sightseeing"],
            lat=stop_info["lat"],
            lon=stop_info["lon"],
            rating=4.7,
            popularity=0.75,
            price_eur=0.0,
            visit_minutes=alloc_days * 240,
            opening_hour=8,
            closing_hour=20,
            indoor=False,
            accessibility=why_days,
            description=" • ".join(todo),
            queue_minutes=0,
            image_hint="global",
            score=90.0,
            score_breakdown={},
        )
        stops: list[ScheduledStop] = []
        if prev_name:
            stops.append(
                ScheduledStop(
                    stop_id=f"py-tr-{idx + 1}",
                    kind="transfer_city",
                    title=f"Travel: {prev_name} → {stop_info['city']} ({leg_km:.0f} km · {format_duration(leg_mins)})",
                    start_time="07:00",
                    end_time="12:00",
                    duration_minutes=leg_mins,
                    crowd_score=30,
                    crowd_label="Low",
                    estimated_cost_eur=round(leg_cost, 2),
                    ai_reason=advice,
                )
            )
        stops.append(
            ScheduledStop(
                stop_id=f"py-st-{idx + 1}",
                kind="attraction",
                title=f"{stop_info['city']} — {stop_info['state']} ({alloc_days} day{'s' if alloc_days != 1 else ''})",
                start_time="09:00",
                end_time="18:00",
                duration_minutes=alloc_days * 240,
                crowd_score=35,
                crowd_label="Low",
                estimated_cost_eur=0.0,
                ai_reason=why_days,
                attraction=att,
            )
        )
        s_date = (cur_dt + timedelta(days=day_cursor)).strftime("%Y-%m-%d")
        e_date = (cur_dt + timedelta(days=day_cursor + alloc_days - 1)).strftime("%Y-%m-%d")
        day_cursor += alloc_days
        span = s_date if alloc_days == 1 else f"{s_date} → {e_date}"

        day_plans.append(
            DayPlan(
                day_number=idx + 1,
                date=span,
                city=stop_info["city"],
                country=country.title(),
                summary=f"{alloc_days} day{'s' if alloc_days != 1 else ''} · {stop_info['highlight']}",
                transport_mode=transport_mode,
                total_distance_km=round(leg_km, 1),
                estimated_cost_eur=round(leg_cost + alloc_days * 45.0, 2),
                weather_summary="Flexible timing",
                temperature_c=22.0,
                rain_probability=20,
                stops=stops,
            )
        )

    dur_label = f"{duration_value} {duration_unit[:-1] if duration_value == 1 and duration_unit.endswith('s') else duration_unit}"
    accom = round(total_days * 32.0 * travellers, 2)
    food = round(total_days * 16.0 * travellers, 2)
    trans_group = round(total_transport * (1 if transport_mode in ("car", "motorcycle") else travellers), 2)
    total_group = round(accom + food + trans_group, 2)

    return TripResponse(
        id=f"py-{uuid.uuid4().hex[:6]}",
        title=f"{country.title()} trip — {dur_label} ({len(ordered)} stops)",
        subtitle=f"Starts in {ordered[0]['city']} · {total_days} total days",
        planning_mode="fixed",
        origin=ordered[0]["city"],
        departure_date=cur_dt.strftime("%Y-%m-%d"),
        duration_days=total_days,
        travellers=travellers,
        transport_mode=transport_mode,  # type: ignore
        pace="balanced",
        budget_per_person=round(total_group / travellers, 2),
        interests=["sightseeing"],
        cities=[s["city"] for s in ordered],
        countries=[country.title()],
        total_distance_km=round(total_km, 1),
        budget=BudgetBreakdown(
            total_group_eur=total_group,
            per_person_eur=round(total_group / travellers, 2),
            transport_eur=trans_group,
            fuel_eur=trans_group if transport_mode in ("car", "motorcycle") else 0.0,
            rental_eur=0.0,
            tolls_parking_eur=0.0,
            accommodation_eur=accom,
            food_eur=food,
            tickets_eur=0.0,
            within_budget=True,
            notes=f"Flexible estimate across {total_days} days ({dur_label}). Adjust days anytime.",
        ),
        days=day_plans,
        flights=flight_legs,
        ai_overview=f"{country.title()} shortest route starting from {ordered[0]['city']} over {dur_label}.",
    )


def build_multicity_trip(
    origin: str,
    destinations: list[dict],
    transport_mode: str,
    departure_date: str,
    budget_per_person: float,
    travellers: int,
) -> TripResponse:
    dest_inputs = [
        DestinationInput(
            city=d["city"],
            country=d.get("country"),
            lat=d.get("lat"),
            lon=d.get("lon"),
            days=int(d.get("days", 2)),
        )
        for d in destinations
    ]
    req = TripGenerateRequest(
        planning_mode="fixed",
        origin=origin,
        departure_date=departure_date,
        destinations=dest_inputs,
        transport_mode=transport_mode,  # type: ignore
        budget_per_person=budget_per_person,
        travellers=travellers,
        pace="balanced",
        interests=["sightseeing", "history", "food"],
    )
    return generate_trip(req)


def get_mode_comparison(origin_city: str, dest_city: str, distance_km: float | None, travellers: int = 1) -> list[dict]:
    return compare_transport_modes(
        get_city_info(origin_city),
        get_city_info(dest_city),
        distance_km=distance_km if distance_km and distance_km > 0 else None,
        travellers=travellers,
    )
