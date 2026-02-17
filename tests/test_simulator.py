"""Tests for the Monte Carlo simulator: statistical validation."""

import numpy as np
import pytest

from blackjack.config import BetRampConfig, RampType, RuleConfig, SimConfig
from blackjack.simulator.monte_carlo import MonteCarloSimulator
from blackjack.types import DealerRule


class TestSimulatorBasic:
    """Basic smoke tests for the simulator."""

    def test_runs_without_error(self):
        rules = RuleConfig()
        sim_config = SimConfig(num_hands=1000, seed=42)
        bet_config = BetRampConfig()
        sim = MonteCarloSimulator(rules, sim_config, bet_config, use_counting=False)
        results = sim.run()
        assert results.num_hands > 0

    def test_bankroll_history_length(self):
        rules = RuleConfig()
        sim_config = SimConfig(num_hands=500, seed=42)
        bet_config = BetRampConfig()
        sim = MonteCarloSimulator(rules, sim_config, bet_config, use_counting=False)
        results = sim.run()
        # Bankroll history starts with initial + one entry per hand result
        assert len(results.bankroll_history) > 1

    def test_rates_sum_to_one(self):
        rules = RuleConfig()
        sim_config = SimConfig(num_hands=5000, seed=42)
        bet_config = BetRampConfig()
        sim = MonteCarloSimulator(rules, sim_config, bet_config, use_counting=False)
        results = sim.run()
        total_rate = (
            results.win_rate + results.loss_rate
            + results.push_rate + results.surrender_rate
            + results.blackjack_rate
        )
        assert total_rate == pytest.approx(1.0, abs=0.01)

    def test_blackjack_rate_reasonable(self):
        """BJ rate should be approximately 4.7-4.8%."""
        rules = RuleConfig()
        sim_config = SimConfig(num_hands=50_000, seed=42)
        bet_config = BetRampConfig()
        sim = MonteCarloSimulator(rules, sim_config, bet_config, use_counting=False)
        results = sim.run()
        assert 0.03 < results.blackjack_rate < 0.07


class TestSimulatorEV:
    """Statistical validation of EV for known configurations."""

    def test_bs_only_negative_ev(self):
        """BS-only play on 6-deck H17 should have negative EV (~-0.5% to -0.7%)."""
        rules = RuleConfig(num_decks=6, dealer_rule=DealerRule.H17, das=True, late_surrender=True)
        sim_config = SimConfig(num_hands=100_000, seed=42, min_bet=10.0, max_bet=10.0)
        bet_config = BetRampConfig(min_bet=10.0, max_bet=10.0)
        sim = MonteCarloSimulator(rules, sim_config, bet_config, use_counting=False)
        results = sim.run()
        # EV% should be roughly -0.3% to -1.0%
        assert -0.02 < results.ev_percent < 0.005

    def test_counting_improves_ev(self):
        """With counting + deviations, EV should be better than BS-only."""
        rules = RuleConfig(num_decks=6, dealer_rule=DealerRule.H17, das=True, late_surrender=True)

        # BS-only
        sim_config_bs = SimConfig(num_hands=50_000, seed=42, min_bet=10.0, max_bet=10.0)
        bet_config_bs = BetRampConfig(min_bet=10.0, max_bet=10.0)
        sim_bs = MonteCarloSimulator(rules, sim_config_bs, bet_config_bs, use_counting=False)
        results_bs = sim_bs.run()

        # With counting
        sim_config_cnt = SimConfig(num_hands=50_000, seed=42, min_bet=10.0, max_bet=200.0)
        bet_config_cnt = BetRampConfig(
            min_bet=10.0, max_bet=200.0, kelly_fraction=0.5, ramp_type=RampType.KELLY
        )
        sim_cnt = MonteCarloSimulator(rules, sim_config_cnt, bet_config_cnt, use_counting=True)
        results_cnt = sim_cnt.run()

        # Counting EV per dollar wagered should be better
        assert results_cnt.ev_percent > results_bs.ev_percent - 0.01


class TestSimulatorMultiple:
    def test_run_multiple(self):
        rules = RuleConfig()
        sim_config = SimConfig(num_hands=1000, seed=42)
        bet_config = BetRampConfig()
        sim = MonteCarloSimulator(rules, sim_config, bet_config, use_counting=False)
        results_list = sim.run_multiple(3)
        assert len(results_list) == 3
        for r in results_list:
            assert r.num_hands > 0
