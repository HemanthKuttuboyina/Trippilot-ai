from __future__ import annotations

import hashlib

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
if "auth_users" not in st.session_state:
    st.session_state.auth_users = {}
if "auth_user" not in st.session_state:
    st.session_state.auth_user = None


@st.dialog("Account")
def auth_dialog() -> None:
    if st.session_state.auth_user:
        u = st.session_state.auth_user
        st.success(f"Signed in as **{u['name']}** ({u['email']})")
        if st.button("Sign out", width="stretch"):
            st.session_state.auth_user = None
            st.rerun()
        return

    tab = st.segmented_control("Action", options=["Sign in", "Create account"], default="Sign in", key="st_auth_tab")
    with st.form("st_auth_form"):
        name = st.text_input("Full name") if tab == "Create account" else ""
        email = st.text_input("Email", placeholder="you@example.com")
        pw = st.text_input("Password", type="password")
        if st.form_submit_button(tab or "Sign in", type="primary", width="stretch"):
            em = email.strip().lower()
            pw_hash = hashlib.sha256(f"trippilot:{pw}".encode()).hexdigest()
            if not em or len(pw) < 4:
                st.error("Enter a valid email and a password of at least 4 characters.")
            elif tab == "Create account":
                if em in st.session_state.auth_users:
                    st.error("Account already exists — switch to Sign in.")
                else:
                    disp = name.strip() or em.split("@")[0]
                    st.session_state.auth_users[em] = {"name": disp, "email": em, "pw_hash": pw_hash}
                    st.session_state.auth_user = {"name": disp, "email": em}
                    st.rerun()
            else:
                rec = st.session_state.auth_users.get(em)
                if not rec or rec["pw_hash"] != pw_hash:
                    st.error("Invalid email or password.")
                else:
                    st.session_state.auth_user = {"name": rec["name"], "email": rec["email"]}
                    st.rerun()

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
    if st.button(
        st.session_state.auth_user["name"] if st.session_state.auth_user else "Sign in",
        icon=":material/account_circle:",
        key="btn_footer_auth",
    ):
        auth_dialog()
    st.link_button("GitHub", "https://github.com/HemanthKuttuboyina/Trippilot-ai", icon=":material/code:")
    st.link_button("Live App", "https://trippilot-ai-bice.vercel.app/", icon=":material/public:")
    st.link_button("Privacy Policy", "https://trippilot-ai-bice.vercel.app/privacy", icon=":material/policy:")
    st.link_button("API Docs", "https://trippilot-ai-bice.vercel.app/docs", icon=":material/api:")
    st.link_button("PWABuilder", "https://www.pwabuilder.com/", icon=":material/android:")
