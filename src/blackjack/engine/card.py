"""Card and Shoe classes."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from blackjack.types import Rank, Suit


@dataclass(frozen=True)
class Card:
    """A single playing card."""

    rank: Rank
    suit: Suit

    @property
    def value(self) -> int:
        """Blackjack point value."""
        return self.rank.bj_value

    @property
    def hilo_tag(self) -> int:
        """Hi-Lo count tag."""
        return self.rank.hilo_tag

    def __repr__(self) -> str:
        return f"{self.rank.label}{self.suit.value}"


def _build_deck() -> list[Card]:
    """Build a standard 52-card deck."""
    return [Card(rank, suit) for suit in Suit for rank in Rank]


class Shoe:
    """Multi-deck shoe with numpy-shuffled cards and cut card."""

    def __init__(self, num_decks: int, penetration: float, rng: np.random.Generator):
        self.num_decks = num_decks
        self.penetration = penetration
        self._rng = rng
        self._cards: list[Card] = []
        self._position: int = 0
        self._cut_card: int = 0
        self.shuffle()

    @property
    def total_cards(self) -> int:
        return self.num_decks * 52

    @property
    def cards_dealt(self) -> int:
        return self._position

    @property
    def cards_remaining(self) -> int:
        return len(self._cards) - self._position

    @property
    def needs_shuffle(self) -> bool:
        """True if the cut card has been reached."""
        return self._position >= self._cut_card

    @property
    def decks_remaining(self) -> float:
        """Estimated decks remaining, minimum 0.5 to avoid instability."""
        return max(self.cards_remaining / 52.0, 0.5)

    def shuffle(self) -> None:
        """Rebuild and shuffle the shoe, reset cut card position."""
        deck = _build_deck()
        self._cards = deck * self.num_decks
        # Numpy shuffle via permutation of indices
        indices = self._rng.permutation(len(self._cards))
        self._cards = [self._cards[i] for i in indices]
        self._position = 0
        self._cut_card = int(len(self._cards) * self.penetration)

    def deal(self) -> Card:
        """Deal the next card from the shoe."""
        if self._position >= len(self._cards):
            raise RuntimeError("Shoe exhausted — should have shuffled at cut card.")
        card = self._cards[self._position]
        self._position += 1
        return card
