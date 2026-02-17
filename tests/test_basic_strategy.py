"""Tests for basic strategy lookups."""

import pytest

from blackjack.config import RuleConfig
from blackjack.engine.card import Card
from blackjack.engine.hand import Hand
from blackjack.strategy.basic_strategy import BasicStrategy
from blackjack.types import Action, DealerRule, Rank, Suit

S = Suit.SPADES


def _hand(*ranks: Rank) -> Hand:
    return Hand([Card(r, S) for r in ranks])


@pytest.fixture
def h17_bs() -> BasicStrategy:
    return BasicStrategy(RuleConfig(dealer_rule=DealerRule.H17))


@pytest.fixture
def s17_bs() -> BasicStrategy:
    return BasicStrategy(RuleConfig(dealer_rule=DealerRule.S17))


class TestH17HardTotals:
    """Spot-check hard total decisions for H17."""

    def test_hard_16_vs_10_hit(self, h17_bs: BasicStrategy):
        h = _hand(Rank.TEN, Rank.SIX)
        assert h17_bs.get_action(h, 10) == Action.SURRENDER  # Rh -> R if allowed

    def test_hard_16_vs_10_no_surrender(self, h17_bs: BasicStrategy):
        h = _hand(Rank.TEN, Rank.SIX)
        assert h17_bs.get_action(h, 10, can_surrender=False) == Action.HIT

    def test_hard_12_vs_4_stand(self, h17_bs: BasicStrategy):
        h = _hand(Rank.TEN, Rank.TWO)
        assert h17_bs.get_action(h, 4) == Action.STAND

    def test_hard_12_vs_2_hit(self, h17_bs: BasicStrategy):
        h = _hand(Rank.TEN, Rank.TWO)
        assert h17_bs.get_action(h, 2) == Action.HIT

    def test_hard_11_vs_6_double(self, h17_bs: BasicStrategy):
        h = _hand(Rank.EIGHT, Rank.THREE)
        assert h17_bs.get_action(h, 6) == Action.DOUBLE

    def test_hard_11_vs_6_no_double(self, h17_bs: BasicStrategy):
        h = _hand(Rank.EIGHT, Rank.THREE)
        assert h17_bs.get_action(h, 6, can_double=False) == Action.HIT

    def test_hard_10_vs_9_double(self, h17_bs: BasicStrategy):
        h = _hand(Rank.SIX, Rank.FOUR)
        assert h17_bs.get_action(h, 9) == Action.DOUBLE

    def test_hard_9_vs_3_double(self, h17_bs: BasicStrategy):
        h = _hand(Rank.FIVE, Rank.FOUR)
        assert h17_bs.get_action(h, 3) == Action.DOUBLE

    def test_hard_13_vs_7_hit(self, h17_bs: BasicStrategy):
        h = _hand(Rank.TEN, Rank.THREE)
        assert h17_bs.get_action(h, 7) == Action.HIT

    def test_hard_17_vs_ace_surrender(self, h17_bs: BasicStrategy):
        h = _hand(Rank.TEN, Rank.SEVEN)
        # H17: 17 vs A is Rs
        assert h17_bs.get_action(h, 11) == Action.SURRENDER

    def test_hard_17_vs_ace_no_surrender(self, h17_bs: BasicStrategy):
        h = _hand(Rank.TEN, Rank.SEVEN)
        assert h17_bs.get_action(h, 11, can_surrender=False) == Action.STAND


class TestH17SoftTotals:
    def test_soft_18_vs_2_stand(self, h17_bs: BasicStrategy):
        h = _hand(Rank.ACE, Rank.SEVEN)
        # H17: soft 18 vs 2 = Ds -> D if allowed, else S
        assert h17_bs.get_action(h, 2) == Action.DOUBLE

    def test_soft_18_vs_2_no_double(self, h17_bs: BasicStrategy):
        h = _hand(Rank.ACE, Rank.SEVEN)
        assert h17_bs.get_action(h, 2, can_double=False) == Action.STAND

    def test_soft_18_vs_9_hit(self, h17_bs: BasicStrategy):
        h = _hand(Rank.ACE, Rank.SEVEN)
        assert h17_bs.get_action(h, 9) == Action.HIT

    def test_soft_17_vs_3_double(self, h17_bs: BasicStrategy):
        h = _hand(Rank.ACE, Rank.SIX)
        assert h17_bs.get_action(h, 3) == Action.DOUBLE

    def test_soft_13_vs_5_double(self, h17_bs: BasicStrategy):
        h = _hand(Rank.ACE, Rank.TWO)
        assert h17_bs.get_action(h, 5) == Action.DOUBLE

    def test_soft_13_vs_5_no_double(self, h17_bs: BasicStrategy):
        h = _hand(Rank.ACE, Rank.TWO)
        assert h17_bs.get_action(h, 5, can_double=False) == Action.HIT


class TestH17Pairs:
    def test_pair_8s_always_split(self, h17_bs: BasicStrategy):
        h = _hand(Rank.EIGHT, Rank.EIGHT)
        for upcard in [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]:
            assert h17_bs.get_action(h, upcard) == Action.SPLIT

    def test_pair_aces_always_split(self, h17_bs: BasicStrategy):
        h = _hand(Rank.ACE, Rank.ACE)
        for upcard in [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]:
            assert h17_bs.get_action(h, upcard) == Action.SPLIT

    def test_pair_10s_always_stand(self, h17_bs: BasicStrategy):
        h = _hand(Rank.TEN, Rank.KING)
        for upcard in [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]:
            assert h17_bs.get_action(h, upcard) == Action.STAND

    def test_pair_5s_vs_6_double(self, h17_bs: BasicStrategy):
        """5,5 should be treated as hard 10 — double, not split."""
        h = _hand(Rank.FIVE, Rank.FIVE)
        assert h17_bs.get_action(h, 6) == Action.DOUBLE

    def test_pair_2s_vs_3_split_with_das(self, h17_bs: BasicStrategy):
        h = _hand(Rank.TWO, Rank.TWO)
        # Ph = split if DAS, else hit; DAS is default true
        assert h17_bs.get_action(h, 3) == Action.SPLIT

    def test_pair_2s_vs_3_no_split(self, h17_bs: BasicStrategy):
        h = _hand(Rank.TWO, Rank.TWO)
        assert h17_bs.get_action(h, 3, can_split=False) == Action.HIT


class TestS17Differences:
    """Verify S17-specific differences from H17."""

    def test_soft_18_vs_2_stand(self, s17_bs: BasicStrategy):
        h = _hand(Rank.ACE, Rank.SEVEN)
        # S17: soft 18 vs 2 = S (not Ds like H17)
        assert s17_bs.get_action(h, 2) == Action.STAND

    def test_hard_17_vs_ace_stand(self, s17_bs: BasicStrategy):
        h = _hand(Rank.TEN, Rank.SEVEN)
        # S17: 17 vs A = S (not Rs like H17)
        assert s17_bs.get_action(h, 11) == Action.STAND

    def test_hard_15_vs_ace_hit(self, s17_bs: BasicStrategy):
        h = _hand(Rank.TEN, Rank.FIVE)
        # S17: 15 vs A = H (not Rh like H17)
        assert s17_bs.get_action(h, 11) == Action.HIT
