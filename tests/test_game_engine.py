"""Tests for the game engine: BJ payouts, splits, surrender, dealer behavior."""

import numpy as np
import pytest

from blackjack.config import RuleConfig
from blackjack.counting.hilo import HiLoCounter
from blackjack.engine.card import Card, Shoe
from blackjack.engine.game import GameEngine, Outcome
from blackjack.engine.hand import Hand
from blackjack.strategy.strategy_engine import StrategyEngine
from blackjack.types import DealerRule, Rank, Suit

S = Suit.SPADES
H = Suit.HEARTS


class MockShoe:
    """A shoe with a predetermined card sequence for testing."""

    def __init__(self, cards: list[Card], num_decks: int = 6):
        self._cards = list(cards)
        self._pos = 0
        self.num_decks = num_decks

    @property
    def cards_remaining(self) -> int:
        return len(self._cards) - self._pos

    @property
    def decks_remaining(self) -> float:
        return max(self.cards_remaining / 52.0, 0.5)

    @property
    def needs_shuffle(self) -> bool:
        return False

    def deal(self) -> Card:
        card = self._cards[self._pos]
        self._pos += 1
        return card

    def shuffle(self) -> None:
        self._pos = 0


def _card(rank: Rank, suit: Suit = S) -> Card:
    return Card(rank, suit)


def _make_engine(
    card_sequence: list[Card],
    rules: RuleConfig | None = None,
) -> GameEngine:
    """Create a game engine with a rigged shoe."""
    if rules is None:
        rules = RuleConfig()
    shoe = MockShoe(card_sequence)
    counter = HiLoCounter(shoe)
    strategy = StrategyEngine(rules, use_deviations=False)
    return GameEngine(shoe, counter, strategy, rules)


class TestBlackjackPayouts:
    def test_player_blackjack_3to2(self):
        """Player BJ pays 3:2 = 1.5x bet."""
        cards = [
            _card(Rank.ACE),    # Player card 1
            _card(Rank.SEVEN),  # Dealer card 1
            _card(Rank.KING),   # Player card 2
            _card(Rank.NINE),   # Dealer card 2
        ]
        engine = _make_engine(cards)
        results = engine.play_round(100.0)
        assert len(results) == 1
        assert results[0].outcome == Outcome.BLACKJACK
        assert results[0].payout == 150.0

    def test_player_blackjack_6to5(self):
        """Player BJ pays 6:5 = 1.2x bet."""
        cards = [
            _card(Rank.ACE),
            _card(Rank.SEVEN),
            _card(Rank.KING),
            _card(Rank.NINE),
        ]
        rules = RuleConfig(bj_pays=1.2)
        engine = _make_engine(cards, rules)
        results = engine.play_round(100.0)
        assert results[0].outcome == Outcome.BLACKJACK
        assert results[0].payout == 120.0

    def test_dealer_blackjack_player_loses(self):
        """Dealer BJ beats non-BJ player hand."""
        cards = [
            _card(Rank.TEN),   # Player
            _card(Rank.ACE),   # Dealer (upcard)
            _card(Rank.NINE),  # Player
            _card(Rank.KING),  # Dealer (hole)
        ]
        engine = _make_engine(cards)
        results = engine.play_round(100.0)
        assert results[0].outcome == Outcome.LOSE
        assert results[0].payout == -100.0

    def test_both_blackjack_push(self):
        """BJ vs BJ is a push."""
        cards = [
            _card(Rank.ACE),
            _card(Rank.ACE, H),
            _card(Rank.KING),
            _card(Rank.KING, H),
        ]
        engine = _make_engine(cards)
        results = engine.play_round(100.0)
        assert results[0].outcome == Outcome.PUSH
        assert results[0].payout == 0.0


class TestSurrender:
    def test_surrender_returns_half_bet(self):
        """Surrendering returns half the bet."""
        # 16 vs 10 with surrender allowed — BS says surrender (Rh)
        cards = [
            _card(Rank.TEN),   # Player
            _card(Rank.TEN, H),# Dealer upcard
            _card(Rank.SIX),   # Player
            _card(Rank.SEVEN), # Dealer hole
        ]
        rules = RuleConfig(late_surrender=True)
        engine = _make_engine(cards, rules)
        results = engine.play_round(100.0)
        assert results[0].outcome == Outcome.SURRENDER
        assert results[0].payout == -50.0


class TestDealerPlay:
    def test_dealer_hits_soft_17_h17(self):
        """Under H17, dealer must hit soft 17."""
        # Player stands on 20, dealer has A+6 (soft 17)
        cards = [
            _card(Rank.TEN),   # Player
            _card(Rank.ACE),   # Dealer upcard
            _card(Rank.KING),  # Player (total 20, stands)
            _card(Rank.SIX),   # Dealer hole (soft 17)
            # Dealer should hit: draw a 3 -> total 20
            _card(Rank.THREE),
        ]
        rules = RuleConfig(dealer_rule=DealerRule.H17, peek=True)
        engine = _make_engine(cards, rules)
        results = engine.play_round(100.0)
        # Player 20 vs dealer 20 = push
        assert results[0].outcome == Outcome.PUSH

    def test_dealer_stands_soft_17_s17(self):
        """Under S17, dealer stands on soft 17."""
        # Player has 18, dealer has A+6 (soft 17)
        cards = [
            _card(Rank.TEN),   # Player
            _card(Rank.ACE),   # Dealer upcard
            _card(Rank.EIGHT), # Player (total 18, stands)
            _card(Rank.SIX),   # Dealer hole (soft 17, stands under S17)
        ]
        rules = RuleConfig(dealer_rule=DealerRule.S17, peek=True)
        engine = _make_engine(cards, rules)
        results = engine.play_round(100.0)
        # Player 18 vs dealer 17 = win
        assert results[0].outcome == Outcome.WIN
        assert results[0].payout == 100.0


class TestPlayerBust:
    def test_player_bust_loses(self):
        """Player busting loses regardless of dealer total."""
        # Player: 10+6=16, hits (vs dealer 10), draws 10 -> bust
        cards = [
            _card(Rank.TEN),       # Player
            _card(Rank.TEN, H),    # Dealer upcard
            _card(Rank.SIX),       # Player (16)
            _card(Rank.SEVEN),     # Dealer hole
            _card(Rank.TEN, Suit.DIAMONDS),  # Player draw -> 26 bust
        ]
        rules = RuleConfig(late_surrender=False)
        engine = _make_engine(cards, rules)
        results = engine.play_round(100.0)
        assert results[0].outcome == Outcome.LOSE
        assert results[0].payout == -100.0
