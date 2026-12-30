from __future__ import annotations

import sys
import uuid
from pathlib import Path
from typing import Optional

# Ensure backend/ is on sys.path (needed by Vercel serverless runtime)
_BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(_BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(_BACKEND_ROOT))

import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.algorithms.optimizer import compare_transport_modes, haversine_km, nearest_neighbor_2opt
from app.algorithms.scheduler import _fmt_time, _to_attraction_out, generate_trip
from app.algorithms.scoring import hourly_crowd_profile, score_attraction
from app.data.catalog import ATTRACTIONS, CITIES, GLOBAL_HUBS, get_city_attractions, get_city_info
from app.data.countries import get_country_stops, list_supported_countries
from app.data.india import INDIA_STATES
from app.schemas.trip import (
    AddFlightRequest,
    AttractionOut,
    BudgetEstimateRequest,
    CustomStopRequest,
    DestinationInput,
    FlightLeg,
    ReplanRequest,
    RouteCompareRequest,
    RouteOptimizeRequest,
    ScheduledStop,
    TripGenerateRequest,
    TripResponse,
)
from app.services.budget_service import estimate_road_trip_budget
from app.services.replan_service import replan_trip
from app.services.weather_service import get_weather_forecast

app = FastAPI(
    title="TripPilot AI API",
    version="1.0.0",
    description="AI-powered, location-based multi-day trip planner backend.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory trip store (pre-seeded with the showcase 6-day European trip)
TRIPS_STORE: dict[str, TripResponse] = {}


def _seed_demo_trip() -> TripResponse:
    demo_req = TripGenerateRequest(
        planning_mode="fixed",
        origin="Paris",
        departure_date="2027-01-15",
        destinations=[
            DestinationInput(city="Paris", days=3),
            DestinationInput(city="Zurich", days=2),
            DestinationInput(city="Milan", days=1),
        ],
        transport_mode="mixed",
        budget_per_person=600,
        travellers=1,
        pace="balanced",
        interests=["sightseeing", "history", "food", "museums", "photography"],
    )
    trip = generate_trip(demo_req)
    trip.id = "demo-eu6"
    trip.title = "6-day European Adventure"
    TRIPS_STORE[trip.id] = trip
    return trip


_seed_demo_trip()


@app.get("/health")
def health():
    return {"status": "healthy", "service": "TripPilot AI", "trips_cached": len(TRIPS_STORE)}


@app.get("/api/countries")
def get_countries():
    return list_supported_countries()


@app.post("/api/trips/flexible", response_model=TripResponse)
async def generate_flexible_trip(payload: dict):
    """Build a simple, ordered route for ANY country and ANY duration (days, months, or years)."""
    from datetime import datetime, timedelta
    from app.algorithms.optimizer import estimate_travel
    from app.schemas.trip import BudgetBreakdown, DayPlan

    country = str(payload.get("country", "India")).strip()
    start_city = str(payload.get("start_city", "")).strip()
    mode = str(payload.get("transport_mode", "car")).strip().lower()
    if mode not in ("car", "train", "flight", "motorcycle", "mixed", "bicycle", "walking"):
        mode = "car"
    travellers = max(1, int(payload.get("travellers", 1)))
    duration_value = max(1, int(payload.get("duration_value", 1)))
    duration_unit = str(payload.get("duration_unit", "months")).strip().lower()
    if duration_unit == "years":
        total_days = duration_value * 365
    elif duration_unit == "months":
        total_days = duration_value * 30
    else:
        total_days = duration_value

    start_date_str = str(payload.get("departure_date", "2027-01-15"))
    try:
        cur_dt = datetime.strptime(start_date_str, "%Y-%m-%d")
    except ValueError:
        cur_dt = datetime(2027, 1, 15)

    # Pull stops for the chosen country (or geocode any custom country worldwide)
    pool = list(get_country_stops(country))
    if not pool:
        geo = await geocode_global(q=country)
        if geo:
            g = geo[0]
            pool = [
                {"state": g["country"], "city": g["name"], "lat": g["lat"], "lon": g["lon"], "highlight": f"Main hub in {g['name']} — add your own stops freely"},
            ]
            # Add optional custom start if different
            if start_city and start_city.lower() != g["name"].lower():
                sg = await geocode_global(q=start_city)
                if sg:
                    s0 = sg[0]
                    pool.insert(0, {"state": s0["country"], "city": s0["name"], "lat": s0["lat"], "lon": s0["lon"], "highlight": f"Starting point: {s0['name']}"})
        else:
            info = get_city_info(start_city or country)
            pool = [{"state": country.title(), "city": info["name"], "lat": info["lat"], "lon": info["lon"], "highlight": f"Flexible base in {info['name']}"}]

    # Start from the requested start_city if it matches a stop in the country
    start_idx = 0
    if start_city:
        sc_low = start_city.lower()
        for idx, st in enumerate(pool):
            if sc_low in st["city"].lower() or sc_low in st["state"].lower():
                start_idx = idx
                break

    # Nearest-neighbor shortest path from the starting point
    remaining = list(pool)
    ordered = [remaining.pop(start_idx)]
    while remaining:
        last = ordered[-1]
        nxt_idx = min(
            range(len(remaining)),
            key=lambda i: haversine_km(last["lat"], last["lon"], remaining[i]["lat"], remaining[i]["lon"]),
        )
        ordered.append(remaining.pop(nxt_idx))

    # Automatically distribute the user's flexible duration (days / months / years) evenly across stops!
    num_stops = len(ordered)
    base_days = max(1, total_days // num_stops)
    extra_days = max(0, total_days - base_days * num_stops) if total_days >= num_stops else 0

    day_plans: list[DayPlan] = []
    flight_legs: list[FlightLeg] = []
    total_km = 0.0
    total_transport = 0.0
    day_cursor = 0

    for idx, st in enumerate(ordered):
        alloc_days = base_days + (1 if idx < extra_days else 0)
        leg_km = 0.0
        leg_mins = 0
        leg_cost = 0.0
        prev_name = None
        if idx > 0:
            prev = ordered[idx - 1]
            prev_name = prev["city"]
            crow = haversine_km(prev["lat"], prev["lon"], st["lat"], st["lon"])
            leg_mode = "flight" if (mode == "flight" or (mode == "mixed" and crow > 650)) else mode
            leg_km, leg_mins, leg_cost = estimate_travel(prev["lat"], prev["lon"], st["lat"], st["lon"], mode=leg_mode, intercity=True)
            total_km += leg_km
            total_transport += leg_cost

            # Build clear flexible travel advice if bus or train can't reach or is too slow
            st_low = st["city"].lower()
            is_island = st_low in ("naha", "palermo", "koh samui", "phuket", "panaji")
            is_mountain = st_low in ("shimla", "gangtok", "itanagar", "kohima", "imphal", "aizawl", "shillong", "chamonix", "hakone", "dehradun")
            if is_island and crow > 200:
                travel_advice = (
                    f"Bus/train cannot cross the sea to {st['city']}. "
                    f"Recommended: take a domestic flight (~{max(60, int(crow/780*60)+120)//60}h) or check ferry routes from the nearest port."
                )
            elif is_mountain:
                travel_advice = (
                    f"Direct trains may stop at the foothills near {st['city']}. "
                    f"If no bus/train reaches directly: take a train to the nearest hub, then continue by shared taxi, rental car, or regional bus; or fly to the nearest regional airport."
                )
            elif crow > 700:
                travel_advice = (
                    f"Long leg ({leg_km:.0f} km). Train/bus takes {max(8, int(crow/65))}h+. "
                    f"Backup option if too slow or unavailable: book a direct flight (~{max(1, int(crow/780)+2)}h total with airport time) or split the journey with an overnight stop halfway."
                )
            elif crow > 300:
                travel_advice = (
                    f"Good for train, highway bus, or self-drive ({leg_km:.0f} km). "
                    f"If tickets are sold out: switch to an express bus, carpool/rental car, or check a short regional flight."
                )
            else:
                travel_advice = (
                    f"Short hop ({leg_km:.0f} km) — easy by local train, bus, or car. "
                    f"If public transit isn't running, use a taxi, rideshare, or rental car/bike."
                )

            if leg_mode == "flight":
                flight_legs.append(
                    FlightLeg(
                        flight_id=f"flx-fl-{idx}",
                        origin=prev["city"],
                        destination=st["city"],
                        airline="Estimated Flight",
                        departure_date=(cur_dt + timedelta(days=day_cursor)).strftime("%Y-%m-%d"),
                        departure_time="08:30",
                        arrival_time="11:30",
                        distance_km=round(leg_km, 1),
                        duration_minutes=leg_mins,
                        price_eur=round(leg_cost, 2),
                        notes=f"{prev['state']} → {st['state']}",
                    )
                )

        # Build clear "what to do" & "why this many days" explanation
        raw_highlights = [h.strip() for h in st["highlight"].replace(" & ", ", ").split(",") if h.strip()]
        todo_items = [
            f"Explore {raw_highlights[0]}" if len(raw_highlights) >= 1 else f"Explore {st['city']} center",
            f"Visit {raw_highlights[1]}" if len(raw_highlights) >= 2 else "Try signature local street food & markets",
            f"Enjoy {raw_highlights[2]}" if len(raw_highlights) >= 3 else "Sunset viewpoint & relaxed evening walk",
        ]
        if alloc_days >= 3:
            todo_items.append(f"Take a flexible day trip or deeper cultural experience around {st['state']}")
        if alloc_days >= 7:
            todo_items.append(f"Include rest days, local workshops, and nearby hidden towns across {st['state']}")

        if alloc_days == 1:
            why_days = f"1 day fits your short schedule: enough for the top highlight in {st['city']} before moving on."
        elif alloc_days <= 3:
            why_days = f"{alloc_days} days gives time to arrive, see the main sights comfortably, enjoy local food, and avoid rushing."
        elif alloc_days <= 7:
            why_days = f"{alloc_days} days matches your {duration_value}-{duration_unit} pace so you can explore {st['city']} and nearby areas in {st['state']} calmly."
        else:
            why_days = f"{alloc_days} days is ideal for slow travel during a {duration_value}-{duration_unit} trip — explore deeper, rest, and work or take side trips across {st['state']}."

        att = AttractionOut(
            id=f"flx-{idx + 1}",
            city=st["city"],
            country=country.title(),
            name=f"{st['city']} ({st['state']})",
            category=f"{alloc_days} day{'s' if alloc_days != 1 else ''}",
            tags=["sightseeing"],
            lat=st["lat"],
            lon=st["lon"],
            rating=4.7,
            popularity=0.75,
            price_eur=0.0,
            visit_minutes=240,
            opening_hour=8,
            closing_hour=20,
            indoor=False,
            accessibility=why_days,
            description=" • ".join(todo_items),
            queue_minutes=0,
            image_hint="global",
            score=90.0,
            score_breakdown={},
        )
        stops = []
        if prev_name:
            dur_txt = f"{leg_mins // 60}h {leg_mins % 60:02d}m"
            stops.append(
                ScheduledStop(
                    stop_id=f"flx-tr-{idx + 1}",
                    kind="transfer_city",
                    title=f"Travel: {prev_name} → {st['city']} ({leg_km:.0f} km · {dur_txt})",
                    start_time="07:00",
                    end_time="12:00",
                    duration_minutes=leg_mins,
                    crowd_score=30,
                    crowd_label="Low",
                    estimated_cost_eur=round(leg_cost, 2),
                    ai_reason=travel_advice,
                )
            )
        stops.append(
            ScheduledStop(
                stop_id=f"flx-st-{idx + 1}",
                kind="attraction",
                title=f"{st['city']} — {st['state']} ({alloc_days} day{'s' if alloc_days != 1 else ''})",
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
        start_label = (cur_dt + timedelta(days=day_cursor)).strftime("%Y-%m-%d")
        end_label = (cur_dt + timedelta(days=day_cursor + alloc_days - 1)).strftime("%Y-%m-%d")
        day_cursor += alloc_days
        date_span = start_label if alloc_days == 1 else f"{start_label} → {end_label}"

        day_plans.append(
            DayPlan(
                day_number=idx + 1,
                date=date_span,
                city=st["city"],
                country=country.title(),
                summary=f"{alloc_days} day{'s' if alloc_days != 1 else ''} · {st['highlight']}",
                transport_mode=mode,
                total_distance_km=round(leg_km, 1),
                estimated_cost_eur=round(leg_cost + alloc_days * 45.0, 2),
                weather_summary="Flexible timing",
                temperature_c=22.0,
                rain_probability=20,
                stops=stops,
            )
        )

    duration_label = f"{duration_value} {duration_unit[:-1] if duration_value == 1 and duration_unit.endswith('s') else duration_unit}"
    accom = round(total_days * 32.0 * travellers, 2)
    food = round(total_days * 16.0 * travellers, 2)
    trans_group = round(total_transport * (1 if mode in ("car", "motorcycle") else travellers), 2)
    total_group = round(accom + food + trans_group, 2)

    trip = TripResponse(
        id=f"flx-{uuid.uuid4().hex[:6]}",
        title=f"{country.title()} Trip — {duration_label} ({len(ordered)} Stops)",
        subtitle=f"Starts in {ordered[0]['city']} · {total_days} total days · Ordered shortest route",
        planning_mode="fixed",
        origin=ordered[0]["city"],
        departure_date=cur_dt.strftime("%Y-%m-%d"),
        duration_days=total_days,
        travellers=travellers,
        transport_mode=mode,  # type: ignore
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
            fuel_eur=trans_group if mode in ("car", "motorcycle") else 0.0,
            rental_eur=0.0,
            tolls_parking_eur=0.0,
            accommodation_eur=accom,
            food_eur=food,
            tickets_eur=0.0,
            within_budget=True,
            notes=f"Flexible estimate across {total_days} days ({duration_label}). Adjust pace and stays anytime.",
        ),
        days=day_plans,
        flights=flight_legs,
        ai_overview=f"{country.title()} ordered route starting from {ordered[0]['city']} across {len(ordered)} stops over {duration_label}.",
    )
    TRIPS_STORE[trip.id] = trip
    return trip


@app.post("/api/trips/{trip_id}/days/{day_number}/adjust", response_model=TripResponse)
def adjust_stop_days(trip_id: str, day_number: int, payload: dict):
    """Flexibly increase or decrease the number of days spent at any stop."""
    trip = TRIPS_STORE.get(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    delta = int(payload.get("delta", 1))
    day = next((d for d in trip.days if d.day_number == day_number), None)
    if not day:
        raise HTTPException(status_code=404, detail="Stop not found")
    main = next((s for s in day.stops if s.kind == "attraction"), None)
    if main:
        cur_days = max(1, main.duration_minutes // 240)
        new_days = max(1, min(60, cur_days + delta))
        main.duration_minutes = new_days * 240
        base_title = main.title.split("(")[0].strip()
        main.title = f"{base_title} ({new_days} day{'s' if new_days != 1 else ''})"
        main.ai_reason = f"Adjusted to {new_days} day{'s' if new_days != 1 else ''} in {day.city} — your flexible pace."
        if main.attraction:
            main.attraction.category = f"{new_days} day{'s' if new_days != 1 else ''}"
            main.attraction.accessibility = main.ai_reason
        day.summary = f"{new_days} day{'s' if new_days != 1 else ''} in {day.city}"

    trip.duration_days = sum(
        max(1, (next((s.duration_minutes for s in d.stops if s.kind == "attraction"), 240) // 240))
        for d in trip.days
    )
    trip.subtitle = f"Starts in {trip.origin} · {trip.duration_days} total days · Flexible route"
    TRIPS_STORE[trip_id] = trip
    return trip


@app.get("/api/india/states")
def get_india_states():
    return INDIA_STATES


@app.post("/api/trips/all-india", response_model=TripResponse)
def generate_all_india_trip(payload: dict):
    """Build a simple, ordered route covering Indian states starting from the user's chosen city."""
    from datetime import datetime, timedelta
    from app.algorithms.optimizer import estimate_travel
    from app.schemas.trip import BudgetBreakdown, DayPlan

    start_name = str(payload.get("start_city", "New Delhi")).strip().lower()
    region = str(payload.get("region", "All")).strip()
    mode = str(payload.get("transport_mode", "car")).strip().lower()
    if mode not in ("car", "train", "flight", "motorcycle", "mixed", "bicycle", "walking"):
        mode = "car"
    travellers = max(1, int(payload.get("travellers", 1)))
    start_date_str = str(payload.get("departure_date", "2027-01-15"))
    try:
        cur_dt = datetime.strptime(start_date_str, "%Y-%m-%d")
    except ValueError:
        cur_dt = datetime(2027, 1, 15)

    # Filter states by region (or all 28 states + Delhi)
    pool = [
        s for s in INDIA_STATES
        if region == "All" or s["region"].lower() == region.lower()
    ]
    if not pool:
        pool = list(INDIA_STATES)

    # Pick the starting state closest to the requested start city
    start_idx = 0
    for idx, st in enumerate(pool):
        if start_name in st["city"].lower() or start_name in st["state"].lower():
            start_idx = idx
            break

    # Nearest-neighbor ordering from chosen start city so the user never backtracks unnecessarily
    remaining = list(pool)
    ordered = [remaining.pop(start_idx)]
    while remaining:
        last = ordered[-1]
        nxt_idx = min(
            range(len(remaining)),
            key=lambda i: haversine_km(last["lat"], last["lon"], remaining[i]["lat"], remaining[i]["lon"]),
        )
        ordered.append(remaining.pop(nxt_idx))

    day_plans: list[DayPlan] = []
    flight_legs: list[FlightLeg] = []
    total_km = 0.0
    total_transport = 0.0

    for idx, st in enumerate(ordered):
        leg_km = 0.0
        leg_mins = 0
        leg_cost = 0.0
        prev_name = None
        if idx > 0:
            prev = ordered[idx - 1]
            prev_name = prev["city"]
            leg_mode = "flight" if (mode == "flight" or (mode == "mixed" and haversine_km(prev["lat"], prev["lon"], st["lat"], st["lon"]) > 750)) else mode
            leg_km, leg_mins, leg_cost = estimate_travel(prev["lat"], prev["lon"], st["lat"], st["lon"], mode=leg_mode, intercity=True)
            total_km += leg_km
            total_transport += leg_cost
            if leg_mode == "flight":
                flight_legs.append(
                    FlightLeg(
                        flight_id=f"ind-fl-{idx}",
                        origin=prev["city"],
                        destination=st["city"],
                        airline="Domestic Flight",
                        departure_date=(cur_dt + timedelta(days=idx)).strftime("%Y-%m-%d"),
                        departure_time="08:30",
                        arrival_time="11:00",
                        distance_km=round(leg_km, 1),
                        duration_minutes=leg_mins,
                        price_eur=round(leg_cost, 2),
                        notes=f"{prev['state']} → {st['state']}",
                    )
                )

        att = AttractionOut(
            id=f"ind-{idx + 1}",
            city=st["city"],
            country="India",
            name=f"{st['state']} — {st['city']}",
            category=f"{st['region']} India",
            tags=["sightseeing"],
            lat=st["lat"],
            lon=st["lon"],
            rating=4.7,
            popularity=0.75,
            price_eur=0.0,
            visit_minutes=240,
            opening_hour=8,
            closing_hour=20,
            indoor=False,
            accessibility="Plan local transport on arrival",
            description=st["highlight"],
            queue_minutes=0,
            image_hint="india",
            score=90.0,
            score_breakdown={},
        )
        stops = []
        if prev_name:
            dur_txt = f"{leg_mins // 60}h {leg_mins % 60:02d}m"
            stops.append(
                ScheduledStop(
                    stop_id=f"ind-tr-{idx + 1}",
                    kind="transfer_city",
                    title=f"Travel: {prev_name} → {st['city']} ({leg_km:.0f} km · {dur_txt})",
                    start_time="07:00",
                    end_time="12:00",
                    duration_minutes=leg_mins,
                    crowd_score=30,
                    crowd_label="Low",
                    estimated_cost_eur=round(leg_cost, 2),
                    ai_reason=f"Shortest next stop from {ordered[idx - 1]['state']} using {mode}.",
                )
            )
        stops.append(
            ScheduledStop(
                stop_id=f"ind-st-{idx + 1}",
                kind="attraction",
                title=f"Visit {st['state']} ({st['city']})",
                start_time="12:30" if prev_name else "09:00",
                end_time="18:30",
                duration_minutes=240,
                crowd_score=40,
                crowd_label="Moderate",
                estimated_cost_eur=0.0,
                ai_reason=st["highlight"],
                attraction=att,
            )
        )
        day_plans.append(
            DayPlan(
                day_number=idx + 1,
                date=(cur_dt + timedelta(days=idx)).strftime("%Y-%m-%d"),
                city=st["city"],
                country="India",
                summary=f"{st['state']} · {st['highlight']}",
                transport_mode=mode,
                total_distance_km=round(leg_km, 1),
                estimated_cost_eur=round(leg_cost + 35.0, 2),
                weather_summary="Check forecast before departure",
                temperature_c=26.0,
                rain_probability=15,
                stops=stops,
            )
        )

    accom = round((len(ordered) - 1) * 28.0 * travellers, 2)
    food = round(len(ordered) * 14.0 * travellers, 2)
    trans_group = round(total_transport * (1 if mode in ("car", "motorcycle") else travellers), 2)
    total_group = round(accom + food + trans_group, 2)

    trip = TripResponse(
        id=f"ind-{uuid.uuid4().hex[:6]}",
        title=f"All India Trip ({region}) — {len(ordered)} States & Hubs",
        subtitle=f"Starts in {ordered[0]['city']} ({ordered[0]['state']}) · Ordered to minimize backtracking",
        planning_mode="fixed",
        origin=ordered[0]["city"],
        departure_date=cur_dt.strftime("%Y-%m-%d"),
        duration_days=len(ordered),
        travellers=travellers,
        transport_mode=mode,  # type: ignore
        pace="balanced",
        budget_per_person=round(total_group / travellers, 2),
        interests=["sightseeing"],
        cities=[s["city"] for s in ordered],
        countries=["India"],
        total_distance_km=round(total_km, 1),
        budget=BudgetBreakdown(
            total_group_eur=total_group,
            per_person_eur=round(total_group / travellers, 2),
            transport_eur=trans_group,
            fuel_eur=trans_group if mode in ("car", "motorcycle") else 0.0,
            rental_eur=0.0,
            tolls_parking_eur=0.0,
            accommodation_eur=accom,
            food_eur=food,
            tickets_eur=0.0,
            within_budget=True,
            notes="Estimated low-to-mid budget per stop across India. Adjust days per state as needed.",
        ),
        days=day_plans,
        flights=flight_legs,
        ai_overview=f"Shortest-path route starting from {ordered[0]['city']} covering {len(ordered)} stops across India ({total_km:,.0f} km total).",
    )
    TRIPS_STORE[trip.id] = trip
    return trip


@app.get("/api/cities")
def list_cities():
    return list(CITIES.values())


@app.get("/api/geocode")
async def geocode_global(q: str = Query(min_length=2)):
    """Search any city or location worldwide via OpenStreetMap Nominatim with global fallback."""
    query = q.strip()
    results = []
    try:
        url = f"https://nominatim.openstreetmap.org/search?format=json&addressdetails=1&limit=6&accept-language=en&q={query}"
        async with httpx.AsyncClient(timeout=4.0, headers={"User-Agent": "TripPilotAI-Prototype/1.0"}) as client:
            resp = await client.get(url)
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
                            "display_name": item.get("display_name", name),
                            "lat": round(float(item["lat"]), 5),
                            "lon": round(float(item["lon"]), 5),
                            "source": "nominatim",
                        }
                    )
    except Exception:
        pass

    if not results:
        ql = query.lower()
        for c in list(CITIES.values()) + GLOBAL_HUBS:
            if ql in c["name"].lower() or ql in c["country"].lower():
                results.append(
                    {
                        "name": c["name"],
                        "country": c["country"],
                        "display_name": f"{c['name']}, {c['country']}",
                        "lat": c["lat"],
                        "lon": c["lon"],
                        "source": "global-hubs",
                    }
                )
    return results[:8]


@app.post("/api/trips/{trip_id}/stops", response_model=TripResponse)
def add_custom_stop(trip_id: str, req: CustomStopRequest):
    trip = TRIPS_STORE.get(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    day = next((d for d in trip.days if d.day_number == req.day_number), None)
    if not day:
        raise HTTPException(status_code=404, detail="Day not found")

    city_info = get_city_info(day.city)
    try:
        sh, sm = req.start_time.split(":")
        start_min = int(sh) * 60 + int(sm)
    except Exception:
        start_min = 10 * 60
    end_str = _fmt_time(start_min + req.duration_minutes)

    att_out = None
    if req.kind == "attraction":
        att_out = AttractionOut(
            id=f"custom-{uuid.uuid4().hex[:6]}",
            city=day.city,
            country=day.country,
            name=req.title,
            category="Custom Stop",
            tags=["custom"],
            lat=req.lat if req.lat is not None else city_info["lat"],
            lon=req.lon if req.lon is not None else city_info["lon"],
            rating=4.8,
            popularity=0.5,
            price_eur=req.estimated_cost_eur,
            visit_minutes=req.duration_minutes,
            opening_hour=0,
            closing_hour=24,
            indoor=req.indoor,
            accessibility="User-added custom activity",
            description=req.notes or "Custom activity added by you.",
            queue_minutes=0,
            image_hint="custom",
            score=100.0,
            score_breakdown={},
        )

    new_stop = ScheduledStop(
        stop_id=f"usr-{uuid.uuid4().hex[:6]}",
        kind=req.kind,
        title=req.title,
        start_time=req.start_time,
        end_time=end_str,
        duration_minutes=req.duration_minutes,
        crowd_score=30,
        crowd_label="Low",
        estimated_cost_eur=req.estimated_cost_eur,
        ai_reason=req.notes or "Added manually by you.",
        attraction=att_out,
    )
    day.stops.append(new_stop)
    day.stops.sort(key=lambda s: s.start_time)
    day.estimated_cost_eur = round(sum(s.estimated_cost_eur for s in day.stops), 2)
    TRIPS_STORE[trip_id] = trip
    return trip


@app.delete("/api/trips/{trip_id}/stops/{stop_id}", response_model=TripResponse)
def remove_stop(trip_id: str, stop_id: str):
    trip = TRIPS_STORE.get(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    for day in trip.days:
        before = len(day.stops)
        day.stops = [s for s in day.stops if s.stop_id != stop_id]
        if len(day.stops) != before:
            day.estimated_cost_eur = round(sum(s.estimated_cost_eur for s in day.stops), 2)
            break
    TRIPS_STORE[trip_id] = trip
    return trip


@app.post("/api/trips/{trip_id}/flights", response_model=TripResponse)
def add_flight(trip_id: str, req: AddFlightRequest):
    trip = TRIPS_STORE.get(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    o_info = get_city_info(req.origin)
    d_info = get_city_info(req.destination)
    dist = haversine_km(o_info["lat"], o_info["lon"], d_info["lat"], d_info["lon"])
    est_mins = max(60, int(round((dist / 780.0) * 60)) + 120) if dist > 50 else 150
    fl = FlightLeg(
        flight_id=f"fl-{uuid.uuid4().hex[:6]}",
        origin=req.origin.strip(),
        destination=req.destination.strip(),
        airline=req.airline.strip() or "Custom Flight",
        flight_number=req.flight_number.strip(),
        departure_date=req.departure_date or trip.departure_date,
        departure_time=req.departure_time,
        arrival_time=req.arrival_time,
        distance_km=round(dist, 1),
        duration_minutes=est_mins,
        price_eur=req.price_eur,
        booking_ref=req.booking_ref.strip(),
        notes=req.notes.strip(),
    )
    trip.flights.append(fl)
    if req.add_to_day:
        day = next((d for d in trip.days if d.day_number == req.add_to_day), None)
        if day:
            day.stops.append(
                ScheduledStop(
                    stop_id=f"flstop-{fl.flight_id}",
                    kind="transfer_city",
                    title=f"✈️ Flight {fl.flight_number or ''}: {fl.origin} → {fl.destination}".strip(),
                    start_time=fl.departure_time,
                    end_time=fl.arrival_time,
                    duration_minutes=fl.duration_minutes,
                    crowd_score=35,
                    crowd_label="Moderate",
                    estimated_cost_eur=fl.price_eur,
                    ai_reason=f"{fl.airline}{(' · Ref ' + fl.booking_ref) if fl.booking_ref else ''}",
                )
            )
            day.stops.sort(key=lambda s: s.start_time)
            day.estimated_cost_eur = round(sum(s.estimated_cost_eur for s in day.stops), 2)
    TRIPS_STORE[trip_id] = trip
    return trip


@app.delete("/api/trips/{trip_id}/flights/{flight_id}", response_model=TripResponse)
def delete_flight(trip_id: str, flight_id: str):
    trip = TRIPS_STORE.get(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    trip.flights = [f for f in trip.flights if f.flight_id != flight_id]
    for d in trip.days:
        d.stops = [s for s in d.stops if s.stop_id != f"flstop-{flight_id}"]
    TRIPS_STORE[trip_id] = trip
    return trip


@app.get("/api/places/search")
def search_places(
    q: str = Query(default=""),
    city: Optional[str] = Query(default=None),
    indoor: Optional[bool] = Query(default=None),
    interests: str = Query(default="sightseeing,history,food"),
):
    interest_list = [i.strip() for i in interests.split(",") if i.strip()]
    results = []
    q_low = q.strip().lower()
    for att in ATTRACTIONS:
        if city and city.lower() != "all" and att["city"].lower() != city.lower():
            continue
        if indoor is not None and att["indoor"] != indoor:
            continue
        if q_low and (
            q_low not in att["name"].lower()
            and q_low not in att["city"].lower()
            and q_low not in att["description"].lower()
            and not any(q_low in t.lower() for t in att["tags"])
        ):
            continue
        sc, br = score_attraction(att, interest_list, distance_km=1.4)
        results.append(_to_attraction_out(att, sc, br))
    results.sort(key=lambda x: x.score, reverse=True)
    return results


@app.get("/api/places/nearby")
def nearby_places(lat: float = 48.8566, lon: float = 2.3522, limit: int = 8):
    ranked = []
    for att in ATTRACTIONS:
        dist = haversine_km(lat, lon, att["lat"], att["lon"])
        sc, br = score_attraction(att, ["sightseeing", "photography"], distance_km=dist)
        out = _to_attraction_out(att, sc, br).model_dump()
        out["distance_km"] = dist
        ranked.append((dist, out))
    ranked.sort(key=lambda x: x[0])
    return [x[1] for x in ranked[:limit]]


@app.get("/api/places/{place_id}")
def get_place(place_id: str):
    for att in ATTRACTIONS:
        if att["id"] == place_id:
            sc, br = score_attraction(att, att["tags"])
            return _to_attraction_out(att, sc, br)
    raise HTTPException(status_code=404, detail="Place not found")


@app.post("/api/trips/generate", response_model=TripResponse)
def create_trip(req: TripGenerateRequest):
    trip = generate_trip(req)
    TRIPS_STORE[trip.id] = trip
    return trip


@app.get("/api/trips")
def list_trips():
    return [
        {
            "id": t.id,
            "title": t.title,
            "subtitle": t.subtitle,
            "duration_days": t.duration_days,
            "cities": t.cities,
            "per_person_eur": t.budget.per_person_eur,
            "transport_mode": t.transport_mode,
        }
        for t in TRIPS_STORE.values()
    ]


@app.get("/api/trips/{trip_id}", response_model=TripResponse)
def get_trip(trip_id: str):
    trip = TRIPS_STORE.get(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


@app.delete("/api/trips/{trip_id}")
def delete_trip(trip_id: str):
    if trip_id in TRIPS_STORE:
        del TRIPS_STORE[trip_id]
        return {"deleted": True, "id": trip_id}
    raise HTTPException(status_code=404, detail="Trip not found")


@app.post("/api/trips/{trip_id}/replan", response_model=TripResponse)
def trigger_replan(trip_id: str, req: ReplanRequest):
    trip = TRIPS_STORE.get(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    updated = replan_trip(trip, req)
    TRIPS_STORE[trip_id] = updated
    return updated


@app.get("/api/trips/{trip_id}/budget")
def get_trip_budget(trip_id: str):
    trip = TRIPS_STORE.get(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip.budget


@app.post("/api/budget/estimate")
def budget_estimate(req: BudgetEstimateRequest):
    return estimate_road_trip_budget(req)


@app.post("/api/routes/optimize")
def optimize_route(req: RouteOptimizeRequest):
    items = [a for a in ATTRACTIONS if a["id"] in set(req.attraction_ids)]
    ordered = nearest_neighbor_2opt(items)
    total_km = sum(
        haversine_km(ordered[i]["lat"], ordered[i]["lon"], ordered[i + 1]["lat"], ordered[i + 1]["lon"])
        for i in range(len(ordered) - 1)
    )
    return {
        "transport_mode": req.transport_mode,
        "total_distance_km": round(total_km, 2),
        "ordered": [a["name"] for a in ordered],
        "attraction_ids": [a["id"] for a in ordered],
    }


@app.post("/api/routes/compare")
def compare_routes(req: RouteCompareRequest):
    origin = get_city_info(req.origin_city)
    dest = get_city_info(req.destination_city)
    return {
        "origin": origin["name"],
        "destination": dest["name"],
        "travellers": req.travellers,
        "modes": compare_transport_modes(origin, dest, distance_km=req.distance_km, travellers=req.travellers),
    }


@app.get("/api/weather")
async def weather(city: str = "Paris"):
    info = get_city_info(city)
    return await get_weather_forecast(info["name"], info["lat"], info["lon"])


@app.get("/api/crowds/{place_id}")
def get_crowd_forecast(place_id: str, date: str = "2027-01-15"):
    att = next((a for a in ATTRACTIONS if a["id"] == place_id), None)
    if not att:
        raise HTTPException(status_code=404, detail="Place not found")
    profile = hourly_crowd_profile(att["popularity"], date_str=date)
    quiet = min(profile, key=lambda x: x["score"])
    peak = max(profile, key=lambda x: x["score"])
    return {
        "place_id": att["id"],
        "name": att["name"],
        "date": date,
        "suggested_window": f"{quiet['label']} – {(quiet['hour'] + 2) % 24:02d}:00",
        "peak_window": f"{peak['label']} – {(peak['hour'] + 2) % 24:02d}:00",
        "note": "Illustrative heuristic prediction, not measured live occupancy.",
        "hourly": profile,
    }


# Serve the frontend SPA directly from ../frontend
FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/")
    def serve_index():
        return FileResponse(str(FRONTEND_DIR / "index.html"))

    @app.get("/manifest.json")
    def serve_manifest():
        return FileResponse(str(FRONTEND_DIR / "manifest.json"), media_type="application/manifest+json")

    @app.get("/sw.js")
    def serve_sw():
        return FileResponse(str(FRONTEND_DIR / "sw.js"), media_type="application/javascript")

    @app.get("/privacy")
    def serve_privacy():
        return FileResponse(str(FRONTEND_DIR / "privacy-policy.html"), media_type="text/html")

    @app.get("/.well-known/assetlinks.json")
    def serve_assetlinks():
        return FileResponse(
            str(FRONTEND_DIR / ".well-known" / "assetlinks.json"),
            media_type="application/json",
        )
