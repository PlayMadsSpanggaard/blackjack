"""Strategy Tables tab: color-coded BS grids with deviation overlay."""

from __future__ import annotations

import streamlit as st

from blackjack.app.components.strategy_grid import (
    render_hard_table,
    render_pair_table,
    render_soft_table,
)
from blackjack.config import RuleConfig
from blackjack.strategy import tables
from blackjack.types import DealerRule


def render(rules: RuleConfig) -> None:
    st.header("Basic Strategy Tables")

    show_devs = st.checkbox(
        "Show Deviation Indices (I18 + F4)",
        value=False,
        help="Overlay Hi-Lo true count thresholds on affected cells",
    )

    if rules.dealer_rule == DealerRule.H17:
        hard_t, soft_t, pair_t = tables.H17_HARD, tables.H17_SOFT, tables.H17_PAIR
    else:
        hard_t, soft_t, pair_t = tables.S17_HARD, tables.S17_SOFT, tables.S17_PAIR

    st.markdown("**Legend:** "
                '<span style="background:#ef4444;color:#fff;padding:2px 6px;">H</span> Hit · '
                '<span style="background:#22c55e;color:#fff;padding:2px 6px;">S</span> Stand · '
                '<span style="background:#3b82f6;color:#fff;padding:2px 6px;">D</span> Double · '
                '<span style="background:#eab308;color:#fff;padding:2px 6px;">P</span> Split · '
                '<span style="background:#f97316;color:#fff;padding:2px 6px;">R</span> Surrender',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(render_hard_table(hard_t, show_devs), unsafe_allow_html=True)
    with col2:
        st.markdown(render_soft_table(soft_t, show_devs), unsafe_allow_html=True)
        st.markdown(render_pair_table(pair_t, show_devs), unsafe_allow_html=True)
