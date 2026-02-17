"""Card Counting tab: live RC/TC display, card input, bet recommendation."""

from __future__ import annotations

import numpy as np
import streamlit as st

from blackjack.config import BetRampConfig, RuleConfig
from blackjack.counting.bet_ramp import BetRamp
from blackjack.counting.edge import EdgeEstimator
from blackjack.counting.hilo import HiLoCounter
from blackjack.engine.card import Shoe
from blackjack.strategy.deviations import ALL_DEVIATIONS, Direction
from blackjack.types import Rank


def render(rules: RuleConfig) -> None:
    st.header("Card Counting Trainer")

    # Initialize session state
    if "counting_rc" not in st.session_state:
        st.session_state.counting_rc = 0
        st.session_state.counting_cards_seen = 0
        st.session_state.counting_history = []

    total_cards = rules.num_decks * 52
    cards_seen = st.session_state.counting_cards_seen
    cards_remaining = max(total_cards - cards_seen, 26)  # min half deck
    decks_remaining = max(cards_remaining / 52.0, 0.5)

    rc = st.session_state.counting_rc
    tc = rc / decks_remaining

    # Card input buttons
    st.subheader("Deal Cards")
    st.write("Click a card rank to add it to the count:")

    cols = st.columns(10)
    rank_labels = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "A"]
    rank_tags = [1, 1, 1, 1, 1, 0, 0, 0, -1, -1]

    for i, (label, tag) in enumerate(zip(rank_labels, rank_tags)):
        with cols[i]:
            if st.button(label, key=f"card_{label}", use_container_width=True):
                st.session_state.counting_rc += tag
                st.session_state.counting_cards_seen += 1
                st.session_state.counting_history.append(label)

    # Reset button
    if st.button("Reset Count"):
        st.session_state.counting_rc = 0
        st.session_state.counting_cards_seen = 0
        st.session_state.counting_history = []
        st.rerun()

    # Recalculate after potential button press
    rc = st.session_state.counting_rc
    cards_seen = st.session_state.counting_cards_seen
    cards_remaining = max(total_cards - cards_seen, 26)
    decks_remaining = max(cards_remaining / 52.0, 0.5)
    tc = rc / decks_remaining

    # Display metrics
    st.subheader("Count Status")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Running Count", rc)
    c2.metric("True Count", f"{tc:.1f}")
    c3.metric("Cards Seen", cards_seen)
    c4.metric("Decks Remaining", f"{decks_remaining:.1f}")

    # Edge and bet recommendation
    edge_est = EdgeEstimator(rules)
    edge = edge_est.edge_at_tc(tc)

    bet_config = BetRampConfig()
    bet_ramp = BetRamp(bet_config)
    recommended_bet = bet_ramp.get_bet(tc, edge, 10000.0)

    st.subheader("Betting Recommendation")
    c1, c2, c3 = st.columns(3)
    c1.metric("Player Edge", f"{edge * 100:.2f}%")
    c2.metric("Recommended Bet", f"${recommended_bet:.0f}")
    c3.metric("Insurance", "Take" if int(tc) >= 3 else "Decline")

    # Active deviations at current TC
    st.subheader("Active Deviations at Current TC")
    tc_int = int(tc)
    active_devs = []
    for dev in ALL_DEVIATIONS:
        if dev.direction == Direction.GTE and tc_int >= dev.index:
            active_devs.append(dev)
        elif dev.direction == Direction.LTE and tc_int <= dev.index:
            active_devs.append(dev)

    if active_devs:
        for dev in active_devs:
            sign = ">=" if dev.direction == Direction.GTE else "<="
            st.write(
                f"**{dev.name}**: {dev.basic_action.value} -> "
                f"**{dev.deviation_action.value}** (TC {sign} {dev.index})"
            )
    else:
        st.write("No deviations active at the current true count.")

    # Card history
    if st.session_state.counting_history:
        st.subheader("Cards Dealt")
        st.write(" ".join(st.session_state.counting_history[-50:]))
