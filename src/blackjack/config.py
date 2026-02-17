"""Configuration dataclasses for rules, simulation, and bet ramps."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from blackjack.types import DealerRule


class RampType(Enum):
    """Bet ramp strategy type."""

    KELLY = "kelly"
    LINEAR = "linear"
    CUSTOM = "custom"


@dataclass(frozen=True)
class RuleConfig:
    """Casino rule configuration (immutable)."""

    num_decks: int = 6
    dealer_rule: DealerRule = DealerRule.H17
    das: bool = True  # Double after split
    max_splits: int = 3  # Maximum re-splits (total 4 hands)
    resplit_aces: bool = False
    hit_split_aces: bool = False
    late_surrender: bool = True
    peek: bool = True  # Dealer peeks for BJ on 10/A
    penetration: float = 0.75  # Cut card position (fraction of shoe)
    bj_pays: float = 1.5  # 3:2 = 1.5, 6:5 = 1.2


@dataclass
class SimConfig:
    """Monte Carlo simulation configuration."""

    num_hands: int = 100_000
    initial_bankroll: float = 10_000.0
    min_bet: float = 10.0
    max_bet: float = 200.0
    wong_in: Optional[float] = None  # TC threshold to enter (None = no wonging)
    wong_out: Optional[float] = None  # TC threshold to exit
    seed: Optional[int] = None


@dataclass
class BetRampConfig:
    """Bet sizing configuration."""

    min_bet: float = 10.0
    max_bet: float = 200.0
    unit: float = 10.0  # Rounding unit
    kelly_fraction: float = 0.5  # Fraction of full Kelly
    ramp_type: RampType = RampType.KELLY
    custom_ramp: dict[int, float] = field(default_factory=dict)
    # custom_ramp maps TC -> bet size, e.g. {1: 10, 2: 20, 3: 40, 4: 80, 5: 160}
