"""Plotly chart builders for the simulator dashboard."""

from __future__ import annotations

import plotly.graph_objects as go

from blackjack.simulator.stats import SimulationResults


def bankroll_chart(results: SimulationResults) -> go.Figure:
    """Line chart of bankroll over hands played."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        y=results.bankroll_history,
        mode="lines",
        name="Bankroll",
        line=dict(color="#3b82f6", width=1.5),
    ))
    fig.update_layout(
        title="Bankroll Over Time",
        xaxis_title="Hands Played",
        yaxis_title="Bankroll ($)",
        template="plotly_white",
        height=400,
    )
    return fig


def tc_distribution_chart(results: SimulationResults) -> go.Figure:
    """Histogram of true count distribution across all hands."""
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=results.tc_distribution,
        nbinsx=40,
        marker_color="#8b5cf6",
        opacity=0.8,
    ))
    fig.update_layout(
        title="True Count Distribution",
        xaxis_title="True Count",
        yaxis_title="Frequency",
        template="plotly_white",
        height=400,
    )
    return fig


def profit_by_tc_chart(results: SimulationResults) -> go.Figure:
    """Bar chart of total profit at each true count bucket."""
    tc_vals = sorted(results.profit_by_tc.keys())
    profits = [results.profit_by_tc[tc] for tc in tc_vals]
    colors = ["#22c55e" if p >= 0 else "#ef4444" for p in profits]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=[str(tc) for tc in tc_vals],
        y=profits,
        marker_color=colors,
    ))
    fig.update_layout(
        title="Profit by True Count",
        xaxis_title="True Count",
        yaxis_title="Total Profit ($)",
        template="plotly_white",
        height=400,
    )
    return fig


def ev_by_tc_chart(results: SimulationResults) -> go.Figure:
    """Bar chart of average EV per hand at each true count."""
    tc_vals = sorted(results.profit_by_tc.keys())
    evs = []
    for tc in tc_vals:
        n = results.hands_by_tc.get(tc, 1)
        evs.append(results.profit_by_tc[tc] / n if n > 0 else 0)
    colors = ["#22c55e" if e >= 0 else "#ef4444" for e in evs]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=[str(tc) for tc in tc_vals],
        y=evs,
        marker_color=colors,
    ))
    fig.update_layout(
        title="Average EV per Hand by True Count",
        xaxis_title="True Count",
        yaxis_title="Avg Profit/Hand ($)",
        template="plotly_white",
        height=400,
    )
    return fig
