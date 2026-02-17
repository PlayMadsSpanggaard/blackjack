"""Tests for Hi-Lo counter accuracy."""

import numpy as np
import pytest

from blackjack.counting.hilo import HiLoCounter
from blackjack.engine.card import Card, Shoe
from blackjack.types import Rank, Suit

S = Suit.SPADES


def _card(rank: Rank) -> Card:
    return Card(rank, S)


class TestHiLoCounter:
    def _make_counter(self, num_decks: int = 6) -> HiLoCounter:
        rng = np.random.default_rng(42)
        shoe = Shoe(num_decks, 0.75, rng)
        return HiLoCounter(shoe)

    def test_initial_count(self):
        counter = self._make_counter()
        assert counter.running_count == 0
        assert counter.true_count == 0.0

    def test_low_cards_positive(self):
        counter = self._make_counter()
        for rank in [Rank.TWO, Rank.THREE, Rank.FOUR, Rank.FIVE, Rank.SIX]:
            counter.observe(_card(rank))
        assert counter.running_count == 5

    def test_high_cards_negative(self):
        counter = self._make_counter()
        for rank in [Rank.TEN, Rank.JACK, Rank.QUEEN, Rank.KING, Rank.ACE]:
            counter.observe(_card(rank))
        assert counter.running_count == -5

    def test_neutral_cards(self):
        counter = self._make_counter()
        for rank in [Rank.SEVEN, Rank.EIGHT, Rank.NINE]:
            counter.observe(_card(rank))
        assert counter.running_count == 0

    def test_balanced_count(self):
        """Full deck is balanced: sum of all tags = 0."""
        counter = self._make_counter(1)
        for suit in Suit:
            for rank in Rank:
                counter.observe(Card(rank, suit))
        assert counter.running_count == 0

    def test_true_count_calculation(self):
        counter = self._make_counter(6)
        # RC = 12, decks remaining ≈ 6.0 (no cards dealt from shoe)
        for _ in range(12):
            counter.observe(_card(Rank.FIVE))  # +1 each
        assert counter.running_count == 12
        # TC = 12 / 6.0 = 2.0
        assert counter.true_count == pytest.approx(2.0, abs=0.1)

    def test_true_count_truncation(self):
        counter = self._make_counter(6)
        for _ in range(7):
            counter.observe(_card(Rank.FIVE))
        # RC = 7, decks remaining ≈ 6.0, TC ≈ 1.17
        assert counter.true_count_truncated == 1

    def test_reset(self):
        counter = self._make_counter()
        counter.observe(_card(Rank.FIVE))
        counter.observe(_card(Rank.ACE))
        counter.reset()
        assert counter.running_count == 0

    def test_full_shoe_deal(self):
        """Deal most of a shoe and verify count stays consistent."""
        rng = np.random.default_rng(123)
        shoe = Shoe(6, 0.75, rng)
        counter = HiLoCounter(shoe)

        dealt_tags = 0
        for _ in range(200):
            card = shoe.deal()
            counter.observe(card)
            dealt_tags += card.hilo_tag

        assert counter.running_count == dealt_tags
