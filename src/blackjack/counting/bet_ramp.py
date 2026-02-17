"""Bet ramp strategies: Kelly criterion, linear, and custom."""

from __future__ import annotations

import math

from blackjack.config import BetRampConfig, RampType


class BetRamp:
    """Computes optimal bet size based on edge and bankroll.

    Kelly criterion: bet = kelly_frac * (edge / variance) * bankroll
    where variance ≈ 1.32 per hand (Griffin).

    Linear: bet = min_bet + (TC - 1) * unit for TC >= 1, else min_bet.
    Custom: user-defined TC -> bet mapping.
    """

    VARIANCE_PER_HAND = 1.32  # Griffin, "The Theory of Blackjack"

    def __init__(self, config: BetRampConfig):
        self.config = config

    def get_bet(
        self,
        true_count: float,
        edge: float,
        bankroll: float,
    ) -> float:
        """Calculate the bet size.

        Args:
            true_count: Current true count.
            edge: Player edge (from EdgeEstimator).
            bankroll: Current bankroll.

        Returns:
            Bet size clamped to [min_bet, max_bet] and rounded to unit.
        """
        if self.config.ramp_type == RampType.KELLY:
            return self._kelly_bet(edge, bankroll)
        elif self.config.ramp_type == RampType.LINEAR:
            return self._linear_bet(true_count)
        else:
            return self._custom_bet(true_count)

    def _kelly_bet(self, edge: float, bankroll: float) -> float:
        """Full or fractional Kelly bet sizing."""
        if edge <= 0:
            return self.config.min_bet
        kelly_bet = self.config.kelly_fraction * (edge / self.VARIANCE_PER_HAND) * bankroll
        return self._clamp_and_round(kelly_bet)

    def _linear_bet(self, true_count: float) -> float:
        """Linear ramp: min_bet + (TC - 1) * unit for TC >= 1."""
        tc_int = int(true_count)
        if tc_int < 1:
            return self.config.min_bet
        bet = self.config.min_bet + (tc_int - 1) * self.config.unit
        return self._clamp_and_round(bet)

    def _custom_bet(self, true_count: float) -> float:
        """Custom ramp: lookup TC in user-defined table."""
        tc_int = int(true_count)
        ramp = self.config.custom_ramp
        if not ramp:
            return self.config.min_bet
        # Find the highest TC key <= current TC
        applicable = [tc for tc in ramp if tc <= tc_int]
        if not applicable:
            return self.config.min_bet
        bet = ramp[max(applicable)]
        return self._clamp_and_round(bet)

    def _clamp_and_round(self, bet: float) -> float:
        """Clamp to [min, max] and round to nearest unit."""
        bet = max(self.config.min_bet, min(bet, self.config.max_bet))
        if self.config.unit > 0:
            bet = math.floor(bet / self.config.unit) * self.config.unit
        return max(bet, self.config.min_bet)
