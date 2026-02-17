"""Statistical collector for Monte Carlo simulation results."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy import stats as sp_stats


@dataclass
class SimulationResults:
    """Aggregated simulation results."""

    num_hands: int
    total_wagered: float
    total_profit: float
    ev_per_hand: float
    ev_percent: float  # As a fraction of total wagered
    std_per_hand: float
    ci_lower: float  # 95% CI lower bound on EV per hand
    ci_upper: float  # 95% CI upper bound on EV per hand
    win_rate: float
    loss_rate: float
    push_rate: float
    surrender_rate: float
    blackjack_rate: float
    max_drawdown: float
    risk_of_ruin: float
    final_bankroll: float
    peak_bankroll: float
    bankroll_history: list[float]
    tc_distribution: list[float]
    profit_by_tc: dict[int, float]
    hands_by_tc: dict[int, int]


class StatCollector:
    """Collects per-hand results and computes aggregate statistics."""

    def __init__(self, initial_bankroll: float):
        self.initial_bankroll = initial_bankroll
        self._payouts: list[float] = []
        self._bets: list[float] = []
        self._bankroll_history: list[float] = [initial_bankroll]
        self._tc_at_hand: list[float] = []
        self._wins = 0
        self._losses = 0
        self._pushes = 0
        self._surrenders = 0
        self._blackjacks = 0
        self._current_bankroll = initial_bankroll
        self._peak_bankroll = initial_bankroll
        self._max_drawdown = 0.0
        # TC-bucketed profit tracking
        self._profit_by_tc: dict[int, float] = {}
        self._hands_by_tc: dict[int, int] = {}

    def record_hand(
        self,
        payout: float,
        bet: float,
        true_count: float,
        is_win: bool,
        is_loss: bool,
        is_push: bool,
        is_surrender: bool,
        is_blackjack: bool,
    ) -> None:
        """Record the result of one hand."""
        self._payouts.append(payout)
        self._bets.append(bet)
        self._tc_at_hand.append(true_count)

        self._current_bankroll += payout
        self._bankroll_history.append(self._current_bankroll)

        if self._current_bankroll > self._peak_bankroll:
            self._peak_bankroll = self._current_bankroll

        drawdown = self._peak_bankroll - self._current_bankroll
        if drawdown > self._max_drawdown:
            self._max_drawdown = drawdown

        if is_win:
            self._wins += 1
        if is_loss:
            self._losses += 1
        if is_push:
            self._pushes += 1
        if is_surrender:
            self._surrenders += 1
        if is_blackjack:
            self._blackjacks += 1

        tc_bucket = int(true_count)
        self._profit_by_tc[tc_bucket] = self._profit_by_tc.get(tc_bucket, 0.0) + payout
        self._hands_by_tc[tc_bucket] = self._hands_by_tc.get(tc_bucket, 0) + 1

    def compute_results(self) -> SimulationResults:
        """Compute aggregate statistics from collected data."""
        n = len(self._payouts)
        if n == 0:
            return SimulationResults(
                num_hands=0, total_wagered=0, total_profit=0,
                ev_per_hand=0, ev_percent=0, std_per_hand=0,
                ci_lower=0, ci_upper=0, win_rate=0, loss_rate=0,
                push_rate=0, surrender_rate=0, blackjack_rate=0,
                max_drawdown=0, risk_of_ruin=0,
                final_bankroll=self.initial_bankroll,
                peak_bankroll=self.initial_bankroll,
                bankroll_history=[self.initial_bankroll],
                tc_distribution=[], profit_by_tc={}, hands_by_tc={},
            )

        payouts = np.array(self._payouts)
        total_wagered = sum(self._bets)
        total_profit = payouts.sum()
        ev_per_hand = payouts.mean()
        std_per_hand = payouts.std(ddof=1) if n > 1 else 0.0

        # 95% CI using t-distribution
        if n > 1 and std_per_hand > 0:
            se = std_per_hand / math.sqrt(n)
            t_crit = sp_stats.t.ppf(0.975, df=n - 1)
            ci_lower = ev_per_hand - t_crit * se
            ci_upper = ev_per_hand + t_crit * se
        else:
            ci_lower = ev_per_hand
            ci_upper = ev_per_hand

        ev_percent = total_profit / total_wagered if total_wagered > 0 else 0.0

        # Risk of Ruin approximation (negative-edge formula)
        # RoR ≈ ((1 - edge) / (1 + edge)) ^ (bankroll / unit)
        # Simplified: if EV > 0, RoR is low; if EV < 0, RoR approaches 1
        avg_bet = total_wagered / n if n > 0 else 1.0
        if ev_per_hand > 0 and std_per_hand > 0:
            # Using the formula: RoR = e^(-2 * edge * bankroll / variance)
            edge_ratio = ev_per_hand / avg_bet
            ror = math.exp(-2 * edge_ratio * self.initial_bankroll / (std_per_hand ** 2))
            ror = min(ror, 1.0)
        else:
            ror = 1.0

        return SimulationResults(
            num_hands=n,
            total_wagered=total_wagered,
            total_profit=float(total_profit),
            ev_per_hand=float(ev_per_hand),
            ev_percent=float(ev_percent),
            std_per_hand=float(std_per_hand),
            ci_lower=float(ci_lower),
            ci_upper=float(ci_upper),
            win_rate=self._wins / n,
            loss_rate=self._losses / n,
            push_rate=self._pushes / n,
            surrender_rate=self._surrenders / n,
            blackjack_rate=self._blackjacks / n,
            max_drawdown=self._max_drawdown,
            risk_of_ruin=ror,
            final_bankroll=self._current_bankroll,
            peak_bankroll=self._peak_bankroll,
            bankroll_history=self._bankroll_history,
            tc_distribution=self._tc_at_hand,
            profit_by_tc=dict(sorted(self._profit_by_tc.items())),
            hands_by_tc=dict(sorted(self._hands_by_tc.items())),
        )
