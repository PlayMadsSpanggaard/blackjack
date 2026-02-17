"""Tests for Hand value calculation."""

import pytest

from blackjack.engine.card import Card
from blackjack.engine.hand import Hand
from blackjack.types import HandType, Rank, Suit

S = Suit.SPADES
H = Suit.HEARTS


def _hand(*ranks: Rank) -> Hand:
    return Hand([Card(r, S) for r in ranks])


class TestHandTotal:
    def test_simple_hard(self):
        h = _hand(Rank.SEVEN, Rank.NINE)
        assert h.total == 16
        assert not h.is_soft

    def test_face_cards(self):
        h = _hand(Rank.KING, Rank.QUEEN)
        assert h.total == 20

    def test_soft_17(self):
        h = _hand(Rank.ACE, Rank.SIX)
        assert h.total == 17
        assert h.is_soft

    def test_soft_21(self):
        h = _hand(Rank.ACE, Rank.KING)
        assert h.total == 21
        assert h.is_soft

    def test_hard_ace(self):
        """Ace becomes 1 when total would exceed 21."""
        h = _hand(Rank.ACE, Rank.SEVEN, Rank.EIGHT)
        assert h.total == 16
        assert not h.is_soft

    def test_two_aces(self):
        h = _hand(Rank.ACE, Rank.ACE)
        assert h.total == 12
        assert h.is_soft

    def test_three_aces(self):
        h = _hand(Rank.ACE, Rank.ACE, Rank.ACE)
        assert h.total == 13
        assert h.is_soft

    def test_bust(self):
        h = _hand(Rank.TEN, Rank.SEVEN, Rank.EIGHT)
        assert h.total == 25
        assert h.is_busted

    def test_ace_not_busted(self):
        h = _hand(Rank.ACE, Rank.FIVE, Rank.SEVEN)
        assert h.total == 13
        assert not h.is_busted
        assert not h.is_soft

    def test_hard_20(self):
        h = _hand(Rank.TEN, Rank.JACK)
        assert h.total == 20

    def test_five_card(self):
        h = _hand(Rank.TWO, Rank.THREE, Rank.FOUR, Rank.FIVE, Rank.SIX)
        assert h.total == 20


class TestHandClassification:
    def test_blackjack(self):
        h = _hand(Rank.ACE, Rank.KING)
        assert h.is_blackjack

    def test_not_blackjack_three_cards(self):
        h = _hand(Rank.SEVEN, Rank.FOUR, Rank.TEN)
        assert h.total == 21
        assert not h.is_blackjack

    def test_not_blackjack_split_hand(self):
        h = _hand(Rank.ACE, Rank.KING)
        h.is_split_hand = True
        assert not h.is_blackjack

    def test_pair_tens(self):
        h = _hand(Rank.TEN, Rank.KING)
        assert h.is_pair
        assert h.pair_value == 10

    def test_pair_aces(self):
        h = _hand(Rank.ACE, Rank.ACE)
        assert h.is_pair
        assert h.pair_value == 11

    def test_pair_fives(self):
        h = _hand(Rank.FIVE, Rank.FIVE)
        assert h.is_pair
        assert h.pair_value == 5

    def test_not_pair(self):
        h = _hand(Rank.TEN, Rank.NINE)
        assert not h.is_pair

    def test_not_pair_three_cards(self):
        h = _hand(Rank.FIVE, Rank.FIVE, Rank.TWO)
        assert not h.is_pair

    def test_hand_type_hard(self):
        h = _hand(Rank.TEN, Rank.SIX)
        assert h.hand_type == HandType.HARD

    def test_hand_type_soft(self):
        h = _hand(Rank.ACE, Rank.SIX)
        assert h.hand_type == HandType.SOFT

    def test_hand_type_pair(self):
        h = _hand(Rank.EIGHT, Rank.EIGHT)
        assert h.hand_type == HandType.PAIR


class TestRankProperties:
    def test_bj_values(self):
        assert Rank.TWO.bj_value == 2
        assert Rank.TEN.bj_value == 10
        assert Rank.JACK.bj_value == 10
        assert Rank.QUEEN.bj_value == 10
        assert Rank.KING.bj_value == 10
        assert Rank.ACE.bj_value == 11

    def test_hilo_tags(self):
        assert Rank.TWO.hilo_tag == 1
        assert Rank.SIX.hilo_tag == 1
        assert Rank.SEVEN.hilo_tag == 0
        assert Rank.NINE.hilo_tag == 0
        assert Rank.TEN.hilo_tag == -1
        assert Rank.ACE.hilo_tag == -1
