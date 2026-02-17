"""Tests for deviation triggers at correct TC thresholds."""

import pytest

from blackjack.config import RuleConfig
from blackjack.engine.card import Card
from blackjack.engine.hand import Hand
from blackjack.strategy.strategy_engine import StrategyEngine
from blackjack.types import Action, DealerRule, Rank, Suit

S = Suit.SPADES


def _hand(*ranks: Rank) -> Hand:
    return Hand([Card(r, S) for r in ranks])


@pytest.fixture
def engine() -> StrategyEngine:
    return StrategyEngine(RuleConfig(dealer_rule=DealerRule.H17), use_deviations=True)


class TestIllustrious18:
    def test_16_vs_10_stand_at_tc0(self, engine: StrategyEngine):
        h = _hand(Rank.TEN, Rank.SIX)
        # BS says hit, deviate to stand at TC >= 0
        assert engine.get_action(h, 10, true_count=0.0) == Action.STAND

    def test_16_vs_10_hit_at_tc_neg1(self, engine: StrategyEngine):
        """At TC=-1, I18 doesn't trigger; BS=Rh resolves to Hit without surrender."""
        h = _hand(Rank.TEN, Rank.SIX)
        assert engine.get_action(h, 10, true_count=-1.0, can_surrender=False) == Action.HIT

    def test_15_vs_10_stand_at_tc4(self, engine: StrategyEngine):
        """At TC=4, I18 triggers: stand instead of hit (surrender disabled to isolate)."""
        h = _hand(Rank.TEN, Rank.FIVE)
        assert engine.get_action(h, 10, true_count=4.0, can_surrender=False) == Action.STAND

    def test_15_vs_10_hit_at_tc3(self, engine: StrategyEngine):
        """At TC=3, I18 doesn't trigger; BS=Rh resolves to Hit without surrender."""
        h = _hand(Rank.TEN, Rank.FIVE)
        assert engine.get_action(h, 10, true_count=3.0, can_surrender=False) == Action.HIT

    def test_12_vs_3_stand_at_tc2(self, engine: StrategyEngine):
        h = _hand(Rank.TEN, Rank.TWO)
        assert engine.get_action(h, 3, true_count=2.0) == Action.STAND

    def test_12_vs_3_hit_at_tc1(self, engine: StrategyEngine):
        h = _hand(Rank.TEN, Rank.TWO)
        assert engine.get_action(h, 3, true_count=1.0) == Action.HIT

    def test_12_vs_2_stand_at_tc3(self, engine: StrategyEngine):
        h = _hand(Rank.TEN, Rank.TWO)
        assert engine.get_action(h, 2, true_count=3.0) == Action.STAND

    def test_12_vs_2_hit_at_tc2(self, engine: StrategyEngine):
        h = _hand(Rank.TEN, Rank.TWO)
        assert engine.get_action(h, 2, true_count=2.0) == Action.HIT

    def test_11_vs_ace_double_at_tc1(self, engine: StrategyEngine):
        h = _hand(Rank.EIGHT, Rank.THREE)
        assert engine.get_action(h, 11, true_count=1.0) == Action.DOUBLE

    def test_12_vs_4_hit_at_tc0(self, engine: StrategyEngine):
        """12 vs 4: BS=Stand, deviate to Hit at TC <= 0."""
        h = _hand(Rank.TEN, Rank.TWO)
        assert engine.get_action(h, 4, true_count=0.0) == Action.HIT

    def test_12_vs_4_stand_at_tc1(self, engine: StrategyEngine):
        h = _hand(Rank.TEN, Rank.TWO)
        assert engine.get_action(h, 4, true_count=1.0) == Action.STAND

    def test_13_vs_2_hit_at_tc_neg1(self, engine: StrategyEngine):
        """13 vs 2: BS=Stand, deviate to Hit at TC <= -1."""
        h = _hand(Rank.TEN, Rank.THREE)
        assert engine.get_action(h, 2, true_count=-1.0) == Action.HIT

    def test_13_vs_2_stand_at_tc0(self, engine: StrategyEngine):
        h = _hand(Rank.TEN, Rank.THREE)
        assert engine.get_action(h, 2, true_count=0.0) == Action.STAND


class TestFab4:
    def test_14_vs_10_surrender_at_tc3(self, engine: StrategyEngine):
        h = _hand(Rank.TEN, Rank.FOUR)
        assert engine.get_action(h, 10, true_count=3.0) == Action.SURRENDER

    def test_14_vs_10_hit_at_tc2(self, engine: StrategyEngine):
        h = _hand(Rank.TEN, Rank.FOUR)
        assert engine.get_action(h, 10, true_count=2.0) == Action.HIT

    def test_15_vs_9_surrender_at_tc2(self, engine: StrategyEngine):
        h = _hand(Rank.TEN, Rank.FIVE)
        assert engine.get_action(h, 9, true_count=2.0) == Action.SURRENDER

    def test_15_vs_ace_surrender_at_tc1(self, engine: StrategyEngine):
        h = _hand(Rank.TEN, Rank.FIVE)
        assert engine.get_action(h, 11, true_count=1.0) == Action.SURRENDER


class TestInsurance:
    def test_insurance_at_tc3(self, engine: StrategyEngine):
        assert engine.should_take_insurance(3.0) is True

    def test_no_insurance_at_tc2(self, engine: StrategyEngine):
        assert engine.should_take_insurance(2.9) is False

    def test_no_insurance_without_deviations(self):
        engine = StrategyEngine(RuleConfig(), use_deviations=False)
        assert engine.should_take_insurance(5.0) is False
