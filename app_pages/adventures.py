from __future__ import annotations

import streamlit as st

from trip_engine import (
    ADVENTURE_CATALOG,
    FX_RATES_FROM_EUR,
    build_custom_adventure,
    fmt_money,
)


@st.dialog("Certification & career guide", width="large")
def show_adventure_dialog(adv: dict, currency: str) -> None:
    st.subheader(f"{adv['icon']} {adv['name']}")
    st.caption(f"{adv['category']} · {adv['level']}")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("First-time try", fmt_money(adv["trial_eur"], currency))
    with c2:
        st.metric("Beginner course", fmt_money(adv["learn_eur"], currency))
    with c3:
        st.metric("Master / Pro path", fmt_money(adv["master_eur"], currency))

    st.info(adv["destinations"], title="Best destinations to learn")
    st.info(f"**Bodies:** {adv['cert']}\n\n**Steps:** {adv['cert_steps']}", title="How to get certified")
    st.success(adv["career"], title="Career & income potential")


st.title("Adventures", icon=":material/paragliding:")
st.caption("Search all 56+ worldwide adventures, enter your budget in any currency, and save your preferred ones.")

with st.container(border=True):
    search_q = st.text_input(
        "Search any adventure",
        placeholder="skydiving, freediving, skiing, surfing, hot air balloon, ice climbing...",
        key="adv_search",
    )
    f1, f2, f3 = st.columns(3)
    with f1:
        budget_val = st.number_input("Your budget", min_value=10, max_value=10000000, value=500, step=50, key="adv_budget")
    with f2:
        currency = st.selectbox(
            "Currency",
            options=list(FX_RATES_FROM_EUR.keys()),
            format_func=lambda code: FX_RATES_FROM_EUR[code]["name"],
            key="adv_currency",
        )
    with f3:
        cat_filter = st.selectbox("Category", options=["All", "Air", "Water", "Snow & Ice", "Land & Mountain"], key="adv_cat")

    view_filter = st.segmented_control(
        "Show",
        options=["All", "In budget", f"Preferred ({len(st.session_state.preferred_adventures)})"],
        default="All",
        key="adv_view_filter",
    ) or "All"

budget_eur = budget_val / FX_RATES_FROM_EUR[currency]["rate"]
all_items = [*ADVENTURE_CATALOG, *st.session_state.custom_adventures]

sq = search_q.strip().lower()
filtered = []
for a in all_items:
    if cat_filter != "All" and a["category"] != cat_filter:
        continue
    if view_filter == "In budget" and a["trial_eur"] > budget_eur:
        continue
    if view_filter.startswith("Preferred") and a["id"] not in st.session_state.preferred_adventures:
        continue
    if sq and sq not in a["name"].lower() and sq not in a["destinations"].lower() and sq not in a["career"].lower():
        continue
    filtered.append(a)

if sq and len(sq) >= 2 and not filtered:
    custom = build_custom_adventure(search_q)
    filtered = [custom]
    st.info(f"No exact match found — generated a custom recommendation for **{custom['name']}**.")

can_try = sum(1 for a in all_items if a["trial_eur"] <= budget_eur)
can_learn = sum(1 for a in all_items if a["learn_eur"] <= budget_eur)
m1, m2, m3 = st.columns(3)
m1.metric("Can try within budget", f"{can_try} / {len(all_items)}")
m2.metric("Can take course within budget", f"{can_learn} / {len(all_items)}")
m3.metric("Budget in EUR", f"€{round(budget_eur):,}")

if not filtered:
    st.caption("No adventures match your filter yet. Tap Prefer on any card to build your list.")
else:
    cols = st.columns(2)
    for idx, adv in enumerate(filtered):
        with cols[idx % 2]:
            with st.container(border=True):
                is_pref = adv["id"] in st.session_state.preferred_adventures
                status_text = (
                    "Learn inside budget"
                    if adv["learn_eur"] <= budget_eur
                    else ("Try inside budget" if adv["trial_eur"] <= budget_eur else f"Need {fmt_money(adv['trial_eur'] - budget_eur, currency)} more")
                )
                st.markdown(f"**{adv['icon']} {adv['name']}**")
                badge_row = st.container(horizontal=True)
                badge_row.badge(adv["category"], color="blue")
                badge_row.badge(
                    status_text,
                    color="green" if adv["learn_eur"] <= budget_eur else ("orange" if adv["trial_eur"] <= budget_eur else "red"),
                )
                st.caption(f"Try: **{fmt_money(adv['trial_eur'], currency)}** · Learn: **{fmt_money(adv['learn_eur'], currency)}** · Master: **{fmt_money(adv['master_eur'], currency)}**")
                st.caption(f"Best spots: {adv['destinations']}")

                b_row = st.container(horizontal=True)
                if b_row.button("Certification & career", key=f"adv_open_{adv['id']}"):
                    show_adventure_dialog(adv, currency)
                if b_row.button("Preferred" if is_pref else "Prefer", icon=":material/favorite:" if is_pref else ":material/favorite_border:", type="primary" if is_pref else "secondary", key=f"adv_pref_{adv['id']}"):
                    if adv.get("category") == "Custom" and not any(c["id"] == adv["id"] for c in st.session_state.custom_adventures):
                        st.session_state.custom_adventures.append(adv)
                    if is_pref:
                        st.session_state.preferred_adventures.remove(adv["id"])
                    else:
                        st.session_state.preferred_adventures.append(adv["id"])
                    st.rerun()

st.caption("Costs, FX rates, and career income ranges are illustrative estimates for planning and comparison.")
