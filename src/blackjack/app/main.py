"""Streamlit entry point with 4 tabs."""

from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="Blackjack Decision Engine",
    page_icon="🃏",
    layout="wide",
)

from blackjack.app.components.sidebar import render_sidebar
from blackjack.app.pages import counting_page, simulator_page, strategy_page, theory_page

st.title("Blackjack Decision Engine")
st.caption("Monte Carlo simulator & strategy analysis for master's thesis research")

rules = render_sidebar()

tab1, tab2, tab3, tab4 = st.tabs([
    "Strategy Tables",
    "Card Counting",
    "Simulator",
    "Theory & Math",
])

with tab1:
    strategy_page.render(rules)

with tab2:
    counting_page.render(rules)

with tab3:
    simulator_page.render(rules)

with tab4:
    theory_page.render(rules)
