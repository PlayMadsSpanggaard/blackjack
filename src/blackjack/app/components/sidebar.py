"""Shared sidebar with rule configuration widgets."""

from __future__ import annotations

import streamlit as st

from blackjack.config import RuleConfig
from blackjack.types import DealerRule


def render_sidebar() -> RuleConfig:
    """Render sidebar rule configuration and return the resulting RuleConfig."""
    st.sidebar.header("Casino Rules")

    num_decks = st.sidebar.selectbox(
        "Number of Decks", [1, 2, 6, 8], index=2
    )

    dealer_rule = st.sidebar.radio(
        "Dealer Rule",
        [DealerRule.H17, DealerRule.S17],
        format_func=lambda x: x.value,
        index=0,
    )

    das = st.sidebar.checkbox("Double After Split (DAS)", value=True)
    late_surrender = st.sidebar.checkbox("Late Surrender", value=True)
    peek = st.sidebar.checkbox("Dealer Peeks for BJ", value=True)

    penetration = st.sidebar.slider(
        "Penetration", 0.50, 0.90, 0.75, 0.05,
        help="Fraction of shoe dealt before shuffle",
    )

    bj_pays = st.sidebar.selectbox(
        "Blackjack Pays",
        [1.5, 1.2],
        format_func=lambda x: "3:2" if x == 1.5 else "6:5",
        index=0,
    )

    max_splits = st.sidebar.number_input(
        "Max Splits", min_value=1, max_value=4, value=3
    )

    resplit_aces = st.sidebar.checkbox("Resplit Aces", value=False)

    return RuleConfig(
        num_decks=num_decks,
        dealer_rule=dealer_rule,
        das=das,
        max_splits=max_splits,
        resplit_aces=resplit_aces,
        late_surrender=late_surrender,
        peek=peek,
        penetration=penetration,
        bj_pays=bj_pays,
    )
