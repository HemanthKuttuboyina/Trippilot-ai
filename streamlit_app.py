from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="TripPilot AI — Python travel planner",
    page_icon=":material/explore:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Shared per-user session state initialized once
if "current_trip" not in st.session_state:
    st.session_state.current_trip = None
if "world_destinations" not in st.session_state:
    st.session_state.world_destinations = [
        {"city": "Paris", "country": "France", "lat": 48.8566, "lon": 2.3522, "days": 3},
        {"city": "Zurich", "country": "Switzerland", "lat": 47.3769, "lon": 8.5417, "days": 2},
    ]
if "geo_results" not in st.session_state:
    st.session_state.geo_results = []
if "preferred_adventures" not in st.session_state:
    st.session_state.preferred_adventures = []
if "custom_adventures" not in st.session_state:
    st.session_state.custom_adventures = []

page = st.navigation(
    [
        st.Page(
            "app_pages/home.py",
            title="Home",
            icon=":material/home:",
            help="Start here with quick country trips across India, Japan, USA, and France.",
        ),
        st.Page(
            "app_pages/plan_trip.py",
            title="Plan trip",
            icon=":material/route:",
            help="Plan any country for days, months, or years, or build a custom multi-city route.",
        ),
        st.Page(
            "app_pages/adventures.py",
            title="Adventures",
            icon=":material/paragliding:",
            help="Search 56+ worldwide adventures by budget and currency, with certifications and careers.",
        ),
        st.Page(
            "app_pages/my_trip.py",
            title="My trip",
            icon=":material/map:",
            help="View your ordered route map, stop details, daily plans, flights, and budget.",
        ),
    ],
    position="top",
)

page.run()

st.divider()
with st.container(horizontal=True, vertical_alignment="center"):
    st.caption("© 2026 TripPilot AI")
    st.link_button("GitHub", "https://github.com/HemanthKuttuboyina/Trippilot-ai", icon=":material/code:")
    st.link_button("Live App", "https://trippilot-ai-bice.vercel.app/", icon=":material/public:")
    st.link_button("Privacy Policy", "https://trippilot-ai-bice.vercel.app/privacy", icon=":material/policy:")
    st.link_button("API Docs", "https://trippilot-ai-bice.vercel.app/docs", icon=":material/api:")
    st.link_button("PWABuilder", "https://www.pwabuilder.com/", icon=":material/android:")
