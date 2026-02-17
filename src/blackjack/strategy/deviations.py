"""Illustrious 18 and Fab 4 index deviations (Schlesinger).

Each deviation specifies a true count threshold at which the player
should deviate from basic strategy. The direction indicates whether
the deviation triggers when TC >= index (gte) or TC <= index (lte).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from blackjack.types import Action, HandType


class Direction(Enum):
    """Whether the deviation triggers at TC >= index or TC <= index."""

    GTE = "gte"  # Deviate when TC >= index
    LTE = "lte"  # Deviate when TC <= index


@dataclass(frozen=True)
class Deviation:
    """A single index deviation from basic strategy."""

    name: str
    hand_type: HandType
    player_value: int  # Hand total (hard/soft) or pair value
    dealer_upcard: int  # Dealer upcard BJ value (2-11)
    index: int  # True count threshold (truncated)
    basic_action: Action  # What BS says to do
    deviation_action: Action  # What to do instead
    direction: Direction  # GTE or LTE


# ─── Illustrious 18 (Schlesinger, "Blackjack Attack") ────────────────────────
# Ordered by expected gain (most valuable first)

ILLUSTRIOUS_18: list[Deviation] = [
    # 1. Insurance (handled separately but included for completeness)
    Deviation("Insurance", HandType.HARD, 0, 11, 3,
              Action.STAND, Action.STAND, Direction.GTE),
    # 2. 16 vs 10: Stand at TC >= 0
    Deviation("16v10", HandType.HARD, 16, 10, 0,
              Action.HIT, Action.STAND, Direction.GTE),
    # 3. 15 vs 10: Stand at TC >= 4
    Deviation("15v10", HandType.HARD, 15, 10, 4,
              Action.HIT, Action.STAND, Direction.GTE),
    # 4. 10 vs 10: Double at TC >= 4
    Deviation("10v10", HandType.HARD, 10, 10, 4,
              Action.HIT, Action.DOUBLE, Direction.GTE),
    # 5. 12 vs 3: Stand at TC >= 2
    Deviation("12v3", HandType.HARD, 12, 3, 2,
              Action.HIT, Action.STAND, Direction.GTE),
    # 6. 12 vs 2: Stand at TC >= 3
    Deviation("12v2", HandType.HARD, 12, 2, 3,
              Action.HIT, Action.STAND, Direction.GTE),
    # 7. 11 vs A: Double at TC >= 1
    Deviation("11vA", HandType.HARD, 11, 11, 1,
              Action.HIT, Action.DOUBLE, Direction.GTE),
    # 8. 9 vs 2: Double at TC >= 1
    Deviation("9v2", HandType.HARD, 9, 2, 1,
              Action.HIT, Action.DOUBLE, Direction.GTE),
    # 9. 10 vs A: Double at TC >= 4
    Deviation("10vA", HandType.HARD, 10, 11, 4,
              Action.HIT, Action.DOUBLE, Direction.GTE),
    # 10. 9 vs 7: Double at TC >= 3
    Deviation("9v7", HandType.HARD, 9, 7, 3,
              Action.HIT, Action.DOUBLE, Direction.GTE),
    # 11. 16 vs 9: Stand at TC >= 5
    Deviation("16v9", HandType.HARD, 16, 9, 5,
              Action.HIT, Action.STAND, Direction.GTE),
    # 12. 13 vs 2: Hit at TC <= -1
    Deviation("13v2", HandType.HARD, 13, 2, -1,
              Action.STAND, Action.HIT, Direction.LTE),
    # 13. 12 vs 4: Hit at TC <= 0
    Deviation("12v4", HandType.HARD, 12, 4, 0,
              Action.STAND, Action.HIT, Direction.LTE),
    # 14. 12 vs 5: Hit at TC <= -2
    Deviation("12v5", HandType.HARD, 12, 5, -2,
              Action.STAND, Action.HIT, Direction.LTE),
    # 15. 12 vs 6: Hit at TC <= -1
    Deviation("12v6", HandType.HARD, 12, 6, -1,
              Action.STAND, Action.HIT, Direction.LTE),
    # 16. 13 vs 3: Hit at TC <= -2
    Deviation("13v3", HandType.HARD, 13, 3, -2,
              Action.STAND, Action.HIT, Direction.LTE),
    # 17. 10 vs 9: Double at TC >= 2 (added value play)
    # Note: Some sources list different plays here; this follows Schlesinger
    # We include the most commonly cited version
    Deviation("TvT_split", HandType.PAIR, 10, 6, 5,
              Action.STAND, Action.SPLIT, Direction.GTE),
    # 18. TT vs 5: Split at TC >= 5
    Deviation("TvT_split5", HandType.PAIR, 10, 5, 5,
              Action.STAND, Action.SPLIT, Direction.GTE),
]

# ─── Fab 4 Surrender Deviations (Schlesinger) ────────────────────────────────

FAB_4: list[Deviation] = [
    # 1. 14 vs 10: Surrender at TC >= 3
    Deviation("14v10_surr", HandType.HARD, 14, 10, 3,
              Action.HIT, Action.SURRENDER, Direction.GTE),
    # 2. 15 vs 10: Surrender at TC >= 0 (already BS in some charts)
    Deviation("15v10_surr", HandType.HARD, 15, 10, 0,
              Action.HIT, Action.SURRENDER, Direction.GTE),
    # 3. 15 vs 9: Surrender at TC >= 2
    Deviation("15v9_surr", HandType.HARD, 15, 9, 2,
              Action.HIT, Action.SURRENDER, Direction.GTE),
    # 4. 15 vs A: Surrender at TC >= 1
    Deviation("15vA_surr", HandType.HARD, 15, 11, 1,
              Action.HIT, Action.SURRENDER, Direction.GTE),
]

ALL_DEVIATIONS: list[Deviation] = ILLUSTRIOUS_18 + FAB_4
