from __future__ import annotations

import json
import uuid

import pandas as pd
import pydeck as pdk
import streamlit as st

from trip_engine import (
    build_daily_plan,
    fetch_city_weather,
    format_duration,
    get_mode_comparison,
    get_recommended_stay,
)
from app.schemas.trip import FlightLeg, ScheduledStop


@st.dialog("Stop details", width="large")
def show_stop_dialog(trip, day_idx: int) -> None:
    day = trip.days[day_idx]
    prev_day = trip.days[day_idx - 1] if day_idx > 0 else None
    next_day = trip.days[day_idx + 1] if day_idx < len(trip.days) - 1 else None
    main_stop = next((s for s in day.stops if s.kind == "attraction"), None)
    transfer = next((s for s in day.stops if s.kind == "transfer_city"), None)
    stay_label = main_stop.attraction.category if (main_stop and main_stop.attraction) else "1 day"
    stay_count = max(1, int(stay_label.split()[0]) if stay_label.split()[0].isdigit() else 1)
    rec = get_recommended_stay(day.city)

    next_transfer = next((s for s in next_day.stops if s.kind == "transfer_city"), None) if next_day else None
    next_travel = (
        f"{format_duration(next_transfer.duration_minutes)} ({next_day.total_distance_km:.0f} km)"
        if next_transfer
        else ""
    )
    leave_str = (
        f"Leave by {'06:30 AM' if next_day.total_distance_km > 400 else '08:30 AM'}"
        + (f" · {next_travel}" if next_travel else "")
        if next_day
        else "Final stop"
    )

    lat = main_stop.attraction.lat if (main_stop and main_stop.attraction) else 48.8566
    lon = main_stop.attraction.lon if (main_stop and main_stop.attraction) else 2.3522
    weather = fetch_city_weather(day.city, lat, lon)

    st.subheader(f"Stop #{day.day_number}: {day.city}")
    st.caption(f"{day.date} · {day.country}")

    g1, g2, g3 = st.columns(3)
    g1.metric("Your stay", stay_label)
    g2.metric("Recommended stay", rec["days"])
    g3.metric("Time to spend", rec["per_day"])

    g4, g5, g6 = st.columns(3)
    g4.metric("Per attraction", rec["per_place"])
    g5.metric("When to leave", leave_str)
    g6.metric("Weather", f"{weather['temperature_c']}°C · {weather['summary']}")

    if transfer:
        st.info(
            f"**{transfer.title}**\n\n**If bus or train is unavailable:** {transfer.ai_reason}",
            title=f"How to reach {day.city}",
        )

    todos = [t.strip() for t in (main_stop.attraction.description if (main_stop and main_stop.attraction) else day.summary).split("•") if t.strip()]
    st.markdown("**Each day plan — where to go & best time**")
    plan_df = pd.DataFrame(build_daily_plan(day.city, todos, stay_count))
    st.dataframe(plan_df, hide_index=True, alt=f"Daily plan for {day.city}")

    if prev_day:
        st.markdown(f"**All travel options ({prev_day.city} → {day.city})**")
        modes = get_mode_comparison(prev_day.city, day.city, day.total_distance_km, trip.travellers)
        comp_df = pd.DataFrame(
            [
                {
                    "Mode": m["label"],
                    "Distance (km)": m["distance_km"],
                    "Time": m["duration_label"],
                    "Cost / person (€)": m["cost_per_person_eur"],
                    "Status": "Recommended" if m["practical"] else "Not ideal",
                    "Note": m["note"],
                }
                for m in modes
            ]
        )
        st.dataframe(comp_df, hide_index=True, alt=f"Travel options from {prev_day.city} to {day.city}")


st.title("My trip", icon=":material/map:")

trip = st.session_state.current_trip
if trip is None:
    st.info("No trip planned yet. Pick a quick starter on Home or create a custom route in Plan trip.", title="Start your first trip")
    if st.button("Go to Plan trip", type="primary"):
        st.switch_page("app_pages/plan_trip.py")
    st.stop()

st.subheader(trip.title)
st.caption(trip.subtitle)

mc = st.columns(4)
mc[0].metric("Start city", trip.origin)
mc[1].metric("Total stops", str(len(trip.days)))
mc[2].metric("Total distance", f"{trip.total_distance_km:,.0f} km")
mc[3].metric("Est. / person", f"€{trip.budget.per_person_eur:,.0f}")

tab_route, tab_flights, tab_budget = st.tabs(["Route & map", f"Flights ({len(trip.flights)})", "Budget & export"])

with tab_route:
    left, right = st.columns([1.05, 0.95], gap="large")

    with right:
        st.markdown("**Interactive route map**")
        points = []
        for d in trip.days:
            ms = next((s for s in d.stops if s.kind == "attraction" and s.attraction), None)
            if ms and ms.attraction:
                points.append({"stop": str(d.day_number), "city": d.city, "lat": ms.attraction.lat, "lon": ms.attraction.lon})

        if points:
            pts_df = pd.DataFrame(points)
            path_data = [{"path": [[p["lon"], p["lat"]] for p in points]}]
            avg_lat = float(pts_df["lat"].mean())
            avg_lon = float(pts_df["lon"].mean())
            lat_span = float(pts_df["lat"].max() - pts_df["lat"].min())
            zoom = 11 if lat_span < 0.2 else (6 if lat_span < 8 else (4 if lat_span < 25 else 3))

            layers = [
                pdk.Layer(
                    "PathLayer",
                    data=path_data,
                    get_path="path",
                    get_color=[13, 122, 95, 220],
                    width_min_pixels=3,
                ),
                pdk.Layer(
                    "ScatterplotLayer",
                    data=pts_df,
                    get_position="[lon, lat]",
                    get_fill_color=[13, 122, 95, 255],
                    get_line_color=[255, 255, 255, 255],
                    line_width_min_pixels=2,
                    get_radius=12000 if zoom <= 6 else 180,
                    radius_min_pixels=10,
                    pickable=True,
                ),
                pdk.Layer(
                    "TextLayer",
                    data=pts_df,
                    get_position="[lon, lat]",
                    get_text="stop",
                    get_color=[255, 255, 255, 255],
                    get_size=12,
                ),
            ]
            st.pydeck_chart(
                pdk.Deck(
                    layers=layers,
                    initial_view_state=pdk.ViewState(latitude=avg_lat, longitude=avg_lon, zoom=zoom),
                    tooltip={"text": "Stop #{stop}: {city}"},
                ),
                height=520,
                alt=f"Route map showing {len(points)} ordered stops for {trip.title}",
            )

    with left:
        with st.expander("Add your own stop or activity", icon=":material/add_circle:"):
            with st.form("add_custom_stop_form"):
                cs_title = st.text_input("Activity / place name")
                cs_day = st.selectbox("Add to stop", options=[d.day_number for d in trip.days], format_func=lambda n: f"Stop #{n} · {trip.days[n - 1].city}")
                cs_time = st.text_input("Start time", value="14:00")
                cs_cost = st.number_input("Cost (€)", min_value=0.0, value=0.0)
                if st.form_submit_button("Add stop", type="primary") and cs_title.strip():
                    target = trip.days[cs_day - 1]
                    target.stops.append(
                        ScheduledStop(
                            stop_id=f"usr-{uuid.uuid4().hex[:6]}",
                            kind="attraction",
                            title=cs_title.strip(),
                            start_time=cs_time,
                            end_time="16:00",
                            duration_minutes=120,
                            estimated_cost_eur=float(cs_cost),
                            ai_reason="Added manually by you.",
                        )
                    )
                    st.toast(f"Added {cs_title.strip()}")
                    st.rerun()

        for idx, day in enumerate(trip.days):
            main_stop = next((s for s in day.stops if s.kind == "attraction"), None)
            next_day = trip.days[idx + 1] if idx < len(trip.days) - 1 else None
            next_tr = next((s for s in next_day.stops if s.kind == "transfer_city"), None) if next_day else None
            rec = get_recommended_stay(day.city)
            stay_lbl = main_stop.attraction.category if (main_stop and main_stop.attraction) else f"Day {day.day_number}"

            with st.container(border=True):
                h1, h2 = st.columns([3, 1.3])
                with h1:
                    prefix = "START: " if idx == 0 else ""
                    st.markdown(f"**{day.day_number}. {prefix}{day.city}** · {stay_lbl}")
                    st.caption(f"{day.date} · Recommended: **{rec['days']}** · {rec['per_day']}")
                with h2:
                    if st.button("Details", key=f"det_{day.day_number}", width="stretch"):
                        show_stop_dialog(trip, idx)

                if next_day:
                    nt_txt = f"{next_day.total_distance_km:.0f} km · {format_duration(next_tr.duration_minutes)}" if next_tr else ""
                    st.caption(f"Next: **{next_day.city}** {nt_txt}")

                ctrl = st.container(horizontal=True, vertical_alignment="center")
                if ctrl.button("−1d", key=f"dec_{day.day_number}") and main_stop:
                    cur = max(1, main_stop.duration_minutes // 240)
                    new_d = max(1, cur - 1)
                    main_stop.duration_minutes = new_d * 240
                    if main_stop.attraction:
                        main_stop.attraction.category = f"{new_d} day{'s' if new_d != 1 else ''}"
                    st.rerun()
                if ctrl.button("+1d", key=f"inc_{day.day_number}") and main_stop:
                    cur = max(1, main_stop.duration_minutes // 240)
                    new_d = min(60, cur + 1)
                    main_stop.duration_minutes = new_d * 240
                    if main_stop.attraction:
                        main_stop.attraction.category = f"{new_d} day{'s' if new_d != 1 else ''}"
                    st.rerun()
                if main_stop:
                    done = ctrl.checkbox("Done", value=main_stop.completed, key=f"done_{day.day_number}")
                    main_stop.completed = done

with tab_flights:
    fl_left, fl_right = st.columns([1.2, 0.8])
    with fl_left:
        st.markdown(f"**Planned flights ({len(trip.flights)})**")
        if not trip.flights:
            st.caption("No flights yet — add any flight on the right.")
        for fl in list(trip.flights):
            with st.container(border=True):
                r1, r2 = st.columns([3, 1], vertical_alignment="center")
                r1.markdown(f"**{fl.origin} → {fl.destination}** · €{fl.price_eur:.0f}\n\n{fl.airline} {fl.flight_number} · {fl.departure_date} {fl.departure_time}")
                if r2.button("Remove", key=f"rm_fl_{fl.flight_id}"):
                    trip.flights = [x for x in trip.flights if x.flight_id != fl.flight_id]
                    st.rerun()

    with fl_right:
        with st.form("add_flight_form"):
            st.markdown("**Add your own flight**")
            f_orig = st.text_input("From", value=trip.origin)
            f_dest = st.text_input("To", placeholder="e.g. Mumbai, Tokyo")
            f_air = st.text_input("Airline", placeholder="e.g. IndiGo, Air France")
            f_price = st.number_input("Ticket price (€)", min_value=0.0, value=180.0)
            if st.form_submit_button("Save flight", type="primary", width="stretch") and f_dest.strip():
                trip.flights.append(
                    FlightLeg(
                        flight_id=f"fl-{uuid.uuid4().hex[:6]}",
                        origin=f_orig.strip(),
                        destination=f_dest.strip(),
                        airline=f_air.strip() or "Custom Flight",
                        departure_date=trip.departure_date,
                        price_eur=float(f_price),
                    )
                )
                st.toast("Flight saved!")
                st.rerun()

with tab_budget:
    b = trip.budget
    budget_df = pd.DataFrame(
        [
            {"Category": "Transport", "Amount (€)": b.transport_eur},
            {"Category": "Accommodation", "Amount (€)": b.accommodation_eur},
            {"Category": "Food", "Amount (€)": b.food_eur},
            {"Category": "Tickets & activities", "Amount (€)": b.tickets_eur},
        ]
    )
    st.bar_chart(budget_df, x="Category", y="Amount (€)", alt=f"Budget breakdown for {trip.title}")
    st.dataframe(budget_df, hide_index=True, alt=f"Budget table for {trip.title}")
    st.caption(b.notes)
    st.download_button(
        "Download trip as JSON",
        data=json.dumps(trip.model_dump(), indent=2),
        file_name=f"trippilot-{trip.id}.json",
        mime="application/json",
        icon=":material/download:",
    )
