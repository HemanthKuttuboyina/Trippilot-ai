from __future__ import annotations

from datetime import date

import streamlit as st

from trip_engine import (
    build_flexible_trip,
    build_multicity_trip,
    geocode_search,
    get_country_time_rec,
    list_supported_countries,
)

st.title("Plan trip", icon=":material/route:")
st.caption("Any country, any duration — days, months, or years.")

plan_mode = st.segmented_control(
    "Planning mode",
    options=["Explore a country", "Custom multi-city / flights"],
    default="Explore a country",
    key="plan_mode_toggle",
)

if plan_mode == "Explore a country":
    with st.container(border=True):
        c1, c2 = st.columns(2)
        with c1:
            country_list = list_supported_countries()
            chosen = st.selectbox("1. Which country?", options=[*country_list, "Other (type below)"], key="cf_country_pick")
            if chosen == "Other (type below)":
                country = st.text_input("Enter any country name", value="Norway", key="cf_country_custom")
            else:
                country = chosen
        with c2:
            start_city = st.text_input("Starting city (optional)", value="", placeholder="e.g. Mumbai, Tokyo, London", key="cf_start_city")

        rec = get_country_time_rec(country)
        rec_row = st.container(horizontal=True, vertical_alignment="center")
        with rec_row:
            st.info(f"**{rec['label']}** — {rec['reason']}", title=f"Recommended full trip for {country}")
            if st.button(f"Use {rec['val']} {rec['unit']}", key="btn_use_rec"):
                st.session_state["cf_dur_val"] = rec["val"]
                st.session_state["cf_dur_unit"] = rec["unit"].title()
                st.toast(f"Set trip time to {rec['val']} {rec['unit']}")

        d1, d2 = st.columns(2)
        with d1:
            dur_val = st.number_input("2. Trip length", min_value=1, max_value=365, value=st.session_state.get("cf_dur_val", rec["val"]), key="cf_dur_val")
        with d2:
            dur_unit = st.segmented_control(
                "Unit",
                options=["Days", "Months", "Years"],
                default=st.session_state.get("cf_dur_unit", rec["unit"].title()),
                key="cf_dur_unit",
            ) or "Months"

        mode = st.pills(
            "3. Travel mode",
            options=["car", "train", "flight", "motorcycle", "mixed"],
            default="car",
            format_func=lambda m: {"car": "Car", "train": "Train", "flight": "Flight", "motorcycle": "Bike / Motorcycle", "mixed": "Mixed"}[m],
            key="cf_mode",
        ) or "car"

        t1, t2 = st.columns(2)
        with t1:
            dep_date = st.date_input("4. Start date", value=date(2027, 1, 15), key="cf_date")
        with t2:
            travellers = st.number_input("Travellers", min_value=1, max_value=20, value=1, key="cf_travellers")

        if st.button("Build my route", type="primary", icon=":material/arrow_forward:", width="stretch"):
            with st.spinner(f"Optimizing route across {country}..."):
                st.session_state.current_trip = build_flexible_trip(
                    country=country,
                    start_city=start_city,
                    duration_value=int(dur_val),
                    duration_unit=dur_unit.lower(),
                    transport_mode=mode,
                    departure_date=dep_date.isoformat(),
                    travellers=int(travellers),
                )
            st.switch_page("app_pages/my_trip.py")

else:
    with st.container(border=True):
        m1, m2 = st.columns(2)
        with m1:
            origin = st.text_input("1. Starting city", value="New Delhi", key="wf_origin")
        with m2:
            w_date = st.date_input("Start date", value=date(2027, 1, 15), key="wf_date")

        st.markdown("**2. Destinations (add any city or country)**")
        for idx, dest in enumerate(st.session_state.world_destinations):
            r1, r2, r3 = st.columns([3, 1.2, 0.8], vertical_alignment="bottom")
            with r1:
                st.markdown(f"**{idx + 1}. {dest['city']}**" + (f" · {dest['country']}" if dest.get("country") else ""))
            with r2:
                new_days = st.number_input("Days", min_value=1, max_value=60, value=int(dest["days"]), key=f"wd_days_{idx}", label_visibility="collapsed")
                st.session_state.world_destinations[idx]["days"] = int(new_days)
            with r3:
                if len(st.session_state.world_destinations) > 1 and st.button("", icon=":material/close:", key=f"wd_rm_{idx}"):
                    st.session_state.world_destinations.pop(idx)
                    st.rerun()

        s1, s2, s3 = st.columns([3, 1, 1.2], vertical_alignment="bottom")
        with s1:
            geo_q = st.text_input("Add any city or country", placeholder="Tokyo, India, Bali, Dubai, Paris...", key="wf_geo_q")
        with s2:
            if st.button("Search", key="wf_geo_btn", width="stretch"):
                st.session_state.geo_results = geocode_search(geo_q)
        with s3:
            if st.button("Add directly", key="wf_geo_direct", width="stretch") and geo_q.strip():
                st.session_state.world_destinations.append({"city": geo_q.strip(), "country": "", "lat": None, "lon": None, "days": 2})
                st.toast(f"Added {geo_q.strip()}")
                st.rerun()

        if st.session_state.geo_results:
            for g_idx, g in enumerate(st.session_state.geo_results):
                gr = st.container(horizontal=True, vertical_alignment="center")
                with gr:
                    st.write(f"**{g['name']}**, {g['country']} ({g['lat']}, {g['lon']})")
                    if st.button("Add", key=f"geo_add_{g_idx}"):
                        st.session_state.world_destinations.append({"city": g["name"], "country": g["country"], "lat": g["lat"], "lon": g["lon"], "days": 2})
                        st.session_state.geo_results = []
                        st.rerun()

        st.caption("Quick-add destinations:")
        qa = st.container(horizontal=True)
        for q_name in ["India", "Japan", "France", "Thailand", "United States", "Dubai", "London", "Italy"]:
            if qa.button(f"+ {q_name}", key=f"qa_{q_name}"):
                hits = geocode_search(q_name)
                if hits:
                    h = hits[0]
                    st.session_state.world_destinations.append({"city": h["name"], "country": h["country"], "lat": h["lat"], "lon": h["lon"], "days": 3})
                else:
                    st.session_state.world_destinations.append({"city": q_name, "country": "", "lat": None, "lon": None, "days": 3})
                st.rerun()

        w_mode = st.pills(
            "3. Travel mode",
            options=["flight", "train", "car", "motorcycle", "mixed"],
            default="flight",
            format_func=lambda m: {"flight": "Flight", "train": "Train", "car": "Car", "motorcycle": "Bike / Motorcycle", "mixed": "Mixed"}[m],
            key="wf_mode",
        ) or "flight"

        b1, b2 = st.columns(2)
        with b1:
            budget_pp = st.number_input("Budget per person (€)", min_value=50, max_value=50000, value=1200, step=50, key="wf_budget")
        with b2:
            w_travellers = st.number_input("Travellers", min_value=1, max_value=20, value=1, key="wf_trav")

        if st.button("Build my worldwide route", type="primary", icon=":material/flight_takeoff:", width="stretch"):
            with st.spinner("Generating multi-city itinerary..."):
                st.session_state.current_trip = build_multicity_trip(
                    origin=origin,
                    destinations=st.session_state.world_destinations,
                    transport_mode=w_mode,
                    departure_date=w_date.isoformat(),
                    budget_per_person=float(budget_pp),
                    travellers=int(w_travellers),
                )
            st.switch_page("app_pages/my_trip.py")
