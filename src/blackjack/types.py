"""Core enumerations for the blackjack engine."""

from __future__ import annotations

from enum import Enum, IntEnum


class Rank(IntEnum):
    """Card ranks. Face cards are 10-valued; Ace is 11 (adjusted in Hand)."""

    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14

    @property
    def bj_value(self) -> int:
        """Blackjack point value (face cards = 10, ace = 11)."""
        if self >= Rank.JACK and self <= Rank.KING:
            return 10
        if self == Rank.ACE:
            return 11
        return int(self)

    @property
    def hilo_tag(self) -> int:
        """Hi-Lo count tag: +1 for 2-6, 0 for 7-9, -1 for 10-A."""
        if self <= Rank.SIX:
            return 1
        if self <= Rank.NINE:
            return 0
        return -1

    @property
    def label(self) -> str:
        """Short label for display."""
        labels = {
            Rank.TWO: "2", Rank.THREE: "3", Rank.FOUR: "4",
            Rank.FIVE: "5", Rank.SIX: "6", Rank.SEVEN: "7",
            Rank.EIGHT: "8", Rank.NINE: "9", Rank.TEN: "10",
            Rank.JACK: "J", Rank.QUEEN: "Q", Rank.KING: "K",
            Rank.ACE: "A",
        }
        return labels[self]


class Suit(Enum):
    """Card suits (irrelevant for blackjack mechanics, included for completeness)."""

    CLUBS = "C"
    DIAMONDS = "D"
    HEARTS = "H"
    SPADES = "S"


class Action(Enum):
    """Player actions, including composite actions resolved at lookup time.

    Composite actions encode fallback behavior:
    - Dh = double if allowed, else hit
    - Ds = double if allowed, else stand
    - Rh = surrender if allowed, else hit
    - Rs = surrender if allowed, else stand
    - Ph = split if DAS allowed, else hit
    """

    HIT = "H"
    STAND = "S"
    DOUBLE = "D"
    SPLIT = "P"
    SURRENDER = "R"
    # Composite actions
    DOUBLE_ELSE_HIT = "Dh"
    DOUBLE_ELSE_STAND = "Ds"
    SURRENDER_ELSE_HIT = "Rh"
    SURRENDER_ELSE_STAND = "Rs"
    SPLIT_ELSE_HIT = "Ph"


class HandType(Enum):
    """Classification of a player hand for strategy lookup."""

    HARD = "hard"
    SOFT = "soft"
    PAIR = "pair"


class DealerRule(Enum):
    """Dealer standing rule."""

    H17 = "H17"  # Dealer hits soft 17
    S17 = "S17"  # Dealer stands on all 17s
