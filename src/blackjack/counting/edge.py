"""Edge estimation based on rule configuration and true count.

Formula: edge = base_edge + TC * 0.005 (0.5% per true count)
Source: Griffin, "The Theory of Blackjack"; Schlesinger, "Blackjack Attack"
"""

from __future__ import annotations

from blackjack.config import RuleConfig
from blackjack.types import DealerRule


# Base house edge estimates by rule configuration (approximate, from published tables).
# These represent the house edge for a basic strategy player (negative = house advantage).
_BASE_EDGES: dict[tuple[int, DealerRule, bool, bool], float] = {
    # (num_decks, dealer_rule, DAS, late_surrender) -> base_edge
    # 6-deck
    (6, DealerRule.H17, True, True): -0.0055,
    (6, DealerRule.H17, True, False): -0.0066,
    (6, DealerRule.H17, False, True): -0.0069,
    (6, DealerRule.H17, False, False): -0.0080,
    (6, DealerRule.S17, True, True): -0.0035,
    (6, DealerRule.S17, True, False): -0.0046,
    (6, DealerRule.S17, False, True): -0.0049,
    (6, DealerRule.S17, False, False): -0.0060,
    # 8-deck
    (8, DealerRule.H17, True, True): -0.0058,
    (8, DealerRule.H17, True, False): -0.0069,
    (8, DealerRule.H17, False, True): -0.0072,
    (8, DealerRule.H17, False, False): -0.0083,
    (8, DealerRule.S17, True, True): -0.0038,
    (8, DealerRule.S17, True, False): -0.0049,
    (8, DealerRule.S17, False, True): -0.0052,
    (8, DealerRule.S17, False, False): -0.0063,
    # 2-deck
    (2, DealerRule.H17, True, True): -0.0038,
    (2, DealerRule.H17, True, False): -0.0046,
    (2, DealerRule.H17, False, True): -0.0052,
    (2, DealerRule.H17, False, False): -0.0060,
    (2, DealerRule.S17, True, True): -0.0014,
    (2, DealerRule.S17, True, False): -0.0021,
    (2, DealerRule.S17, False, True): -0.0028,
    (2, DealerRule.S17, False, False): -0.0035,
    # 1-deck
    (1, DealerRule.H17, True, True): -0.0017,
    (1, DealerRule.H17, True, False): -0.0020,
    (1, DealerRule.H17, False, True): -0.0031,
    (1, DealerRule.H17, False, False): -0.0034,
    (1, DealerRule.S17, True, True): 0.0018,
    (1, DealerRule.S17, True, False): 0.0015,
    (1, DealerRule.S17, False, True): 0.0004,
    (1, DealerRule.S17, False, False): 0.0001,
}


class EdgeEstimator:
    """Estimates the player's edge given rules and current true count."""

    def __init__(self, rules: RuleConfig):
        self.rules = rules
        self._base_edge = self._lookup_base_edge(rules)

    @property
    def base_edge(self) -> float:
        """Base house edge for a basic strategy player (no counting)."""
        return self._base_edge

    def edge_at_tc(self, true_count: float) -> float:
        """Player edge at a given true count.

        Formula: edge = base_edge + TC * 0.005
        Positive return means player advantage.
        """
        return self._base_edge + true_count * 0.005

    @staticmethod
    def _lookup_base_edge(rules: RuleConfig) -> float:
        """Look up the base edge; interpolate if exact combo not found."""
        key = (rules.num_decks, rules.dealer_rule, rules.das, rules.late_surrender)
        edge = _BASE_EDGES.get(key)
        if edge is not None:
            # Adjust for non-standard BJ payout
            if rules.bj_pays != 1.5:
                # 6:5 costs ~1.4% vs 3:2
                edge -= (1.5 - rules.bj_pays) * 0.0224
            return edge

        # Fallback: find closest deck count
        closest_decks = min(_BASE_EDGES.keys(), key=lambda k: abs(k[0] - rules.num_decks))
        fallback_key = (closest_decks[0], rules.dealer_rule, rules.das, rules.late_surrender)
        edge = _BASE_EDGES.get(fallback_key, -0.005)

        # Deck adjustment: ~0.02% per additional deck beyond 1
        if rules.num_decks != closest_decks[0]:
            deck_diff = rules.num_decks - closest_decks[0]
            edge -= deck_diff * 0.0002

        if rules.bj_pays != 1.5:
            edge -= (1.5 - rules.bj_pays) * 0.0224

        return edge
