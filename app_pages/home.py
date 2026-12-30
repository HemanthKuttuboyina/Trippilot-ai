from __future__ import annotations

import streamlit as st

from trip_engine import build_flexible_trip

st.title("TripPilot AI", icon=":material/explore:")
st.caption("100% Python smart travel & adventure planner — any country, any duration, days, months, or years.")

with st.container(border=True):
    st.subheader("Where do you want to start?")
    st.write(
        "Plan a complete route across **any country or worldwide** for **days, months, or years**. "
        "See recommended stay lengths, daily plans, travel backups if bus/train isn't available, flights, and 56+ adventures."
    )
    row = st.container(horizontal=True)
    if row.button("Plan a trip", type="primary", icon=":material/route:"):
        st.switch_page("app_pages/plan_trip.py")
    if row.button("Explore adventures", icon=":material/paragliding:"):
        st.switch_page("app_pages/adventures.py")

cols = st.columns(4)
with cols[0]:
    st.metric("Countries", "Any worldwide")
with cols[1]:
    st.metric("Trip length", "Day to year")
with cols[2]:
    st.metric("Adventures", "56+ catalog")
with cols[3]:
    st.metric("Runtime", "100% Python")

st.subheader("Quick start examples")
st.caption("Tap any country to build an ordered shortest-path route immediately.")

quick_trips = [
    ("India — 2 months", "India", "New Delhi", 2, "months", "car", "28 states + Delhi (~12,900 km) ordered without backtracking."),
    ("Japan — 14 days", "Japan", "Tokyo", 14, "days", "train", "Tokyo, Hakone, Kyoto, Osaka, Hiroshima, Fukuoka, Okinawa & Sapporo."),
    ("USA — 1 month", "United States", "New York", 1, "months", "car", "Coast-to-coast across 11 major cities & national parks."),
    ("France — 10 days", "France", "Paris", 10, "days", "train", "Paris, Normandy, Loire, Bordeaux, Lyon, Alps & Riviera."),
]

q_cols = st.columns(2)
for i, (label, country, start_city, d_val, d_unit, mode, desc) in enumerate(quick_trips):
    with q_cols[i % 2]:
        with st.container(border=True):
            st.markdown(f"**{label}**")
            st.caption(desc)
            if st.button(f"Open {country} route", key=f"qs_{country}", width="stretch"):
                with st.spinner(f"Building {country} route..."):
                    st.session_state.current_trip = build_flexible_trip(
                        country=country,
                        start_city=start_city,
                        duration_value=d_val,
                        duration_unit=d_unit,
                        transport_mode=mode,
                        departure_date="2027-01-15",
                        travellers=1,
                    )
                st.switch_page("app_pages/my_trip.py")
