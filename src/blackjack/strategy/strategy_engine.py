"""Strategy engine that merges basic strategy with index deviations."""

from __future__ import annotations

from blackjack.config import RuleConfig
from blackjack.engine.hand import Hand
from blackjack.strategy.basic_strategy import BasicStrategy
from blackjack.strategy.deviations import (
    ALL_DEVIATIONS,
    Deviation,
    Direction,
)
from blackjack.types import Action, HandType


class StrategyEngine:
    """Combines basic strategy with Hi-Lo count deviations.

    Checks applicable deviations against the live true count first,
    then falls back to basic strategy.
    """

    def __init__(self, rules: RuleConfig, use_deviations: bool = True):
        self.rules = rules
        self.bs = BasicStrategy(rules)
        self.use_deviations = use_deviations
        # Pre-index deviations by (hand_type, player_value, dealer_upcard)
        # Multiple deviations can exist per key (e.g., I18 stand + F4 surrender)
        self._deviation_map: dict[tuple[HandType, int, int], list[Deviation]] = {}
        if use_deviations:
            for dev in ALL_DEVIATIONS:
                key = (dev.hand_type, dev.player_value, dev.dealer_upcard)
                self._deviation_map.setdefault(key, []).append(dev)

    def get_action(
        self,
        hand: Hand,
        dealer_upcard_value: int,
        true_count: float = 0.0,
        can_double: bool = True,
        can_split: bool = True,
        can_surrender: bool = True,
    ) -> Action:
        """Return the optimal action considering deviations and BS.

        Args:
            hand: Player's hand.
            dealer_upcard_value: Dealer upcard (2-11).
            true_count: Current true count (truncated for comparison).
            can_double: Doubling allowed.
            can_split: Splitting allowed.
            can_surrender: Surrender allowed.
        """
        tc_int = int(true_count)  # Truncate for index comparison

        if self.use_deviations:
            devs = self._find_deviations(hand, dealer_upcard_value)
            for dev in devs:
                if self._deviation_triggers(dev, tc_int):
                    action = dev.deviation_action
                    resolved = BasicStrategy._resolve(
                        action, can_double, can_split, can_surrender
                    )
                    # If the resolved action is the same as what BS would give
                    # (e.g., surrender resolved to hit because can_surrender=False),
                    # check remaining deviations
                    if resolved != action and resolved == dev.basic_action:
                        continue
                    return resolved

        return self.bs.get_action(
            hand, dealer_upcard_value,
            can_double=can_double,
            can_split=can_split,
            can_surrender=can_surrender,
        )

    def should_take_insurance(self, true_count: float) -> bool:
        """Insurance is +EV at TC >= +3 (Hi-Lo)."""
        return self.use_deviations and int(true_count) >= 3

    def _find_deviations(self, hand: Hand, dealer_upcard: int) -> list[Deviation]:
        """Look up all deviations for this hand/upcard combo."""
        result: list[Deviation] = []
        ht = hand.hand_type
        if ht == HandType.PAIR:
            key = (HandType.PAIR, hand.pair_value, dealer_upcard)
            result.extend(self._deviation_map.get(key, []))
        value = hand.total
        key = (ht, value, dealer_upcard)
        result.extend(self._deviation_map.get(key, []))
        return result

    @staticmethod
    def _deviation_triggers(dev: Deviation, tc_int: int) -> bool:
        """Check if the deviation triggers at the current true count."""
        if dev.direction == Direction.GTE:
            return tc_int >= dev.index
        return tc_int <= dev.index
