"""Simulator tab: config panel, run button, results dashboard."""

from __future__ import annotations

import streamlit as st

from blackjack.app.components.charts import (
    bankroll_chart,
    ev_by_tc_chart,
    profit_by_tc_chart,
    tc_distribution_chart,
)
from blackjack.config import BetRampConfig, RampType, RuleConfig, SimConfig
from blackjack.simulator.monte_carlo import MonteCarloSimulator


def render(rules: RuleConfig) -> None:
    st.header("Monte Carlo Simulator")

    # Configuration
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Simulation Settings")
        num_hands = st.number_input(
            "Number of Hands", 1000, 10_000_000, 100_000, step=10_000
        )
        initial_bankroll = st.number_input(
            "Initial Bankroll ($)", 100.0, 1_000_000.0, 10_000.0, step=1000.0
        )
        seed = st.number_input("Random Seed (0=random)", 0, 999999, 42)
        use_counting = st.checkbox("Use Hi-Lo Counting", value=True)
        use_deviations = st.checkbox("Use Index Deviations (I18 + F4)", value=True)

    with col2:
        st.subheader("Bet Ramp")
        min_bet = st.number_input("Min Bet ($)", 1.0, 1000.0, 10.0, step=5.0)
        max_bet = st.number_input("Max Bet ($)", 10.0, 10000.0, 200.0, step=10.0)
        unit = st.number_input("Bet Unit ($)", 1.0, 100.0, 10.0, step=5.0)
        ramp_type = st.selectbox(
            "Ramp Type",
            [RampType.KELLY, RampType.LINEAR, RampType.CUSTOM],
            format_func=lambda x: x.value.title(),
        )
        kelly_frac = st.slider("Kelly Fraction", 0.1, 1.0, 0.5, 0.05)

        # Wonging
        st.subheader("Wonging")
        use_wonging = st.checkbox("Enable Wonging", value=False)
        wong_in = st.number_input("Wong In TC", -5, 10, 1) if use_wonging else None
        wong_out = st.number_input("Wong Out TC", -5, 10, 0) if use_wonging else None

    sim_config = SimConfig(
        num_hands=num_hands,
        initial_bankroll=initial_bankroll,
        min_bet=min_bet,
        max_bet=max_bet,
        wong_in=float(wong_in) if wong_in is not None else None,
        wong_out=float(wong_out) if wong_out is not None else None,
        seed=seed if seed != 0 else None,
    )

    bet_config = BetRampConfig(
        min_bet=min_bet,
        max_bet=max_bet,
        unit=unit,
        kelly_fraction=kelly_frac,
        ramp_type=ramp_type,
    )

    # Run button
    if st.button("Run Simulation", type="primary", use_container_width=True):
        progress_bar = st.progress(0.0)
        status_text = st.empty()

        def on_progress(done: int, total: int) -> None:
            pct = done / total if total > 0 else 0
            progress_bar.progress(pct)
            status_text.text(f"Simulating... {done:,}/{total:,} hands")

        simulator = MonteCarloSimulator(
            rules=rules,
            sim_config=sim_config,
            bet_config=bet_config,
            use_counting=use_counting,
            use_deviations=use_deviations,
        )

        results = simulator.run(progress_callback=on_progress)
        progress_bar.progress(1.0)
        status_text.text("Simulation complete!")

        st.session_state.sim_results = results

    # Display results
    if "sim_results" in st.session_state:
        results = st.session_state.sim_results
        st.divider()
        st.subheader("Results")

        # Metric cards
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Hands Played", f"{results.num_hands:,}")
        m2.metric("EV per Hand", f"${results.ev_per_hand:.4f}")
        m3.metric("EV %", f"{results.ev_percent * 100:.3f}%")
        m4.metric("Final Bankroll", f"${results.final_bankroll:,.0f}")

        m5, m6, m7, m8 = st.columns(4)
        m5.metric("Win Rate", f"{results.win_rate * 100:.1f}%")
        m6.metric("BJ Rate", f"{results.blackjack_rate * 100:.2f}%")
        m7.metric("Max Drawdown", f"${results.max_drawdown:,.0f}")
        m8.metric("Risk of Ruin", f"{results.risk_of_ruin * 100:.1f}%")

        st.write(
            f"**95% CI on EV/hand:** "
            f"[${results.ci_lower:.4f}, ${results.ci_upper:.4f}]"
        )

        hourly_ev = results.ev_per_hand * 80  # ~80 hands/hour
        st.write(f"**Estimated Hourly EV (80 hands/hr):** ${hourly_ev:.2f}")

        # Charts
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(bankroll_chart(results), use_container_width=True)
        with c2:
            st.plotly_chart(tc_distribution_chart(results), use_container_width=True)

        c3, c4 = st.columns(2)
        with c3:
            st.plotly_chart(profit_by_tc_chart(results), use_container_width=True)
        with c4:
            st.plotly_chart(ev_by_tc_chart(results), use_container_width=True)

        # Stats table
        with st.expander("Detailed Statistics by True Count"):
            import pandas as pd
            tc_data = []
            for tc in sorted(results.hands_by_tc.keys()):
                n = results.hands_by_tc[tc]
                profit = results.profit_by_tc.get(tc, 0)
                tc_data.append({
                    "True Count": tc,
                    "Hands": n,
                    "Total Profit": f"${profit:,.2f}",
                    "Avg Profit/Hand": f"${profit / n:.4f}" if n > 0 else "N/A",
                    "% of Hands": f"{n / results.num_hands * 100:.1f}%",
                })
            st.dataframe(pd.DataFrame(tc_data), use_container_width=True)
