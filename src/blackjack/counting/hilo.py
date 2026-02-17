"""Hi-Lo card counting system."""

from __future__ import annotations

from blackjack.engine.card import Card, Shoe


class HiLoCounter:
    """Hi-Lo card counting: RC tracking and TC calculation.

    Hi-Lo tags: 2-6 = +1, 7-9 = 0, 10-A = -1.
    TC = RC / decks_remaining (min 0.5 decks to avoid instability).
    TC is truncated (floored toward zero) for index comparisons.
    """

    def __init__(self, shoe: Shoe):
        self._shoe = shoe
        self._running_count: int = 0

    @property
    def running_count(self) -> int:
        return self._running_count

    @property
    def true_count(self) -> float:
        """TC = RC / estimated decks remaining."""
        return self._running_count / self._shoe.decks_remaining

    @property
    def true_count_truncated(self) -> int:
        """TC truncated toward zero for index comparisons (Schlesinger convention)."""
        return int(self.true_count)

    def observe(self, card: Card) -> None:
        """Observe a dealt card and update the running count."""
        self._running_count += card.hilo_tag

    def reset(self) -> None:
        """Reset the running count (call after shoe shuffle)."""
        self._running_count = 0
