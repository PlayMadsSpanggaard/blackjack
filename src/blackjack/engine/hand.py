"""Hand class for blackjack hand evaluation."""

from __future__ import annotations

from blackjack.engine.card import Card
from blackjack.types import HandType, Rank


class Hand:
    """A blackjack hand with optimal total calculation."""

    def __init__(self, cards: list[Card] | None = None):
        self.cards: list[Card] = list(cards) if cards else []
        self.bet: float = 0.0
        self.is_doubled: bool = False
        self.is_split_hand: bool = False
        self.is_surrendered: bool = False
        self.from_split_aces: bool = False

    def add_card(self, card: Card) -> None:
        self.cards.append(card)

    @property
    def total(self) -> int:
        """Optimal hand total, counting aces as 11 or 1."""
        total = 0
        aces = 0
        for card in self.cards:
            total += card.value
            if card.rank == Rank.ACE:
                aces += 1
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        return total

    @property
    def is_soft(self) -> bool:
        """True if the hand contains an ace counted as 11."""
        total = 0
        aces = 0
        for card in self.cards:
            total += card.value
            if card.rank == Rank.ACE:
                aces += 1
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        # Soft if at least one ace is still counted as 11
        return aces > 0 and total <= 21

    @property
    def is_pair(self) -> bool:
        """True if initial two cards have equal blackjack value."""
        if len(self.cards) != 2:
            return False
        return self.cards[0].value == self.cards[1].value

    @property
    def pair_value(self) -> int | None:
        """The blackjack value of the pair, or None if not a pair.

        For aces, returns 11 to distinguish from 10-value pairs.
        """
        if not self.is_pair:
            return None
        return self.cards[0].value

    @property
    def is_blackjack(self) -> bool:
        """Natural blackjack: exactly 2 cards totaling 21, not from a split."""
        return (
            len(self.cards) == 2
            and self.total == 21
            and not self.is_split_hand
        )

    @property
    def is_busted(self) -> bool:
        return self.total > 21

    @property
    def hand_type(self) -> HandType:
        """Classify hand for strategy table lookup."""
        if self.is_pair and len(self.cards) == 2:
            return HandType.PAIR
        if self.is_soft:
            return HandType.SOFT
        return HandType.HARD

    @property
    def num_cards(self) -> int:
        return len(self.cards)

    def __repr__(self) -> str:
        cards_str = " ".join(repr(c) for c in self.cards)
        return f"Hand({cards_str} = {self.total})"
