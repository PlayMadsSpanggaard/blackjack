"""Monte Carlo blackjack simulator."""

from __future__ import annotations

from typing import Callable, Optional

import numpy as np

from blackjack.config import BetRampConfig, RuleConfig, SimConfig
from blackjack.counting.bet_ramp import BetRamp
from blackjack.counting.edge import EdgeEstimator
from blackjack.counting.hilo import HiLoCounter
from blackjack.engine.card import Shoe
from blackjack.engine.game import GameEngine, Outcome
from blackjack.simulator.stats import SimulationResults, StatCollector
from blackjack.strategy.strategy_engine import StrategyEngine


class MonteCarloSimulator:
    """Runs Monte Carlo blackjack simulations.

    Manages shoe shuffling, hand-by-hand play, wonging logic,
    bet sizing, and statistical collection.
    """

    def __init__(
        self,
        rules: RuleConfig,
        sim_config: SimConfig,
        bet_config: BetRampConfig,
        use_counting: bool = True,
        use_deviations: bool = True,
    ):
        self.rules = rules
        self.sim_config = sim_config
        self.bet_config = bet_config
        self.use_counting = use_counting
        self.use_deviations = use_deviations and use_counting

    def run(
        self,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ) -> SimulationResults:
        """Run a single simulation.

        Args:
            progress_callback: Called with (hands_played, total_hands) for progress updates.

        Returns:
            Aggregated simulation results.
        """
        seed = self.sim_config.seed
        rng = np.random.default_rng(seed)

        shoe = Shoe(self.rules.num_decks, self.rules.penetration, rng)
        counter = HiLoCounter(shoe)
        strategy = StrategyEngine(self.rules, use_deviations=self.use_deviations)
        edge_estimator = EdgeEstimator(self.rules)
        bet_ramp = BetRamp(self.bet_config)
        engine = GameEngine(shoe, counter, strategy, self.rules)

        collector = StatCollector(self.sim_config.initial_bankroll)
        bankroll = self.sim_config.initial_bankroll
        hands_played = 0
        total_hands = self.sim_config.num_hands

        while hands_played < total_hands:
            # Shuffle check
            if shoe.needs_shuffle:
                shoe.shuffle()
                counter.reset()

            tc = counter.true_count if self.use_counting else 0.0

            # Wonging logic
            if self.sim_config.wong_in is not None:
                if tc < self.sim_config.wong_in:
                    # Deal a burn card to advance the shoe
                    # (simulates sitting out while others play)
                    card = shoe.deal()
                    counter.observe(card)
                    continue

            if self.sim_config.wong_out is not None:
                if tc < self.sim_config.wong_out and hands_played > 0:
                    card = shoe.deal()
                    counter.observe(card)
                    continue

            # Bankroll check
            if bankroll < self.sim_config.min_bet:
                break  # Busted out

            # Determine bet
            if self.use_counting:
                edge = edge_estimator.edge_at_tc(tc)
                bet = bet_ramp.get_bet(tc, edge, bankroll)
            else:
                bet = self.sim_config.min_bet

            bet = min(bet, bankroll)

            # Play the round
            results = engine.play_round(bet)

            # Record results
            for result in results:
                bankroll += result.payout
                collector.record_hand(
                    payout=result.payout,
                    bet=result.bet,
                    true_count=tc,
                    is_win=result.outcome == Outcome.WIN,
                    is_loss=result.outcome == Outcome.LOSE,
                    is_push=result.outcome == Outcome.PUSH,
                    is_surrender=result.outcome == Outcome.SURRENDER,
                    is_blackjack=result.outcome == Outcome.BLACKJACK,
                )

            hands_played += 1

            if progress_callback and hands_played % 1000 == 0:
                progress_callback(hands_played, total_hands)

        if progress_callback:
            progress_callback(hands_played, total_hands)

        return collector.compute_results()

    def run_multiple(
        self,
        n_runs: int,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ) -> list[SimulationResults]:
        """Run multiple independent simulations for cross-run confidence intervals.

        Args:
            n_runs: Number of independent simulation runs.
            progress_callback: Called with (run_completed, total_runs).

        Returns:
            List of SimulationResults, one per run.
        """
        results: list[SimulationResults] = []
        base_seed = self.sim_config.seed

        for i in range(n_runs):
            # Each run gets a unique seed (if base seed is set)
            if base_seed is not None:
                self.sim_config.seed = base_seed + i
            else:
                self.sim_config.seed = None

            result = self.run()
            results.append(result)

            if progress_callback:
                progress_callback(i + 1, n_runs)

        # Restore original seed
        self.sim_config.seed = base_seed
        return results
