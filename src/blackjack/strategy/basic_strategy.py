"""Basic strategy lookup with composite action resolution."""

from __future__ import annotations

from blackjack.config import RuleConfig
from blackjack.engine.hand import Hand
from blackjack.strategy import tables
from blackjack.types import Action, DealerRule, HandType


class BasicStrategy:
    """Looks up the correct basic strategy action for any hand vs dealer upcard.

    Selects H17 or S17 table set based on rules, then resolves composite
    actions (Dh, Ds, Rh, Rs, Ph) based on what the player is currently
    allowed to do.
    """

    def __init__(self, rules: RuleConfig):
        self.rules = rules
        if rules.dealer_rule == DealerRule.H17:
            self._hard = tables.H17_HARD
            self._soft = tables.H17_SOFT
            self._pair = tables.H17_PAIR
        else:
            self._hard = tables.S17_HARD
            self._soft = tables.S17_SOFT
            self._pair = tables.S17_PAIR

    def get_action(
        self,
        hand: Hand,
        dealer_upcard_value: int,
        can_double: bool = True,
        can_split: bool = True,
        can_surrender: bool = True,
    ) -> Action:
        """Return the resolved basic strategy action.

        Args:
            hand: The player's current hand.
            dealer_upcard_value: Dealer upcard BJ value (2-11).
            can_double: Whether doubling is allowed right now.
            can_split: Whether splitting is allowed right now.
            can_surrender: Whether surrender is allowed right now.
        """
        raw = self._lookup_raw(hand, dealer_upcard_value)
        return self._resolve(raw, can_double, can_split, can_surrender)

    def _lookup_raw(self, hand: Hand, dealer_upcard: int) -> Action:
        """Get the raw (possibly composite) action from the table."""
        ht = hand.hand_type

        if ht == HandType.PAIR:
            key = (hand.pair_value, dealer_upcard)
            action = self._pair.get(key)
            if action is not None:
                return action
            # Fall through to hard/soft if pair value not in table

        if ht == HandType.SOFT or (ht == HandType.PAIR and hand.is_soft):
            key = (hand.total, dealer_upcard)
            action = self._soft.get(key)
            if action is not None:
                return action

        # Hard lookup (also fallback)
        key = (hand.total, dealer_upcard)
        action = self._hard.get(key)
        if action is not None:
            return action

        # Edge case: total > 21 (busted) or < 5 shouldn't happen in normal play
        if hand.total >= 17:
            return Action.STAND
        return Action.HIT

    @staticmethod
    def _resolve(
        action: Action,
        can_double: bool,
        can_split: bool,
        can_surrender: bool,
    ) -> Action:
        """Resolve composite actions based on current capabilities."""
        if action == Action.DOUBLE_ELSE_HIT:
            return Action.DOUBLE if can_double else Action.HIT
        if action == Action.DOUBLE_ELSE_STAND:
            return Action.DOUBLE if can_double else Action.STAND
        if action == Action.SURRENDER_ELSE_HIT:
            return Action.SURRENDER if can_surrender else Action.HIT
        if action == Action.SURRENDER_ELSE_STAND:
            return Action.SURRENDER if can_surrender else Action.STAND
        if action == Action.SPLIT_ELSE_HIT:
            return Action.SPLIT if can_split else Action.HIT
        if action == Action.DOUBLE:
            return Action.DOUBLE if can_double else Action.HIT
        if action == Action.SPLIT:
            return Action.SPLIT if can_split else Action.HIT
        if action == Action.SURRENDER:
            return Action.SURRENDER if can_surrender else Action.HIT
        return action
