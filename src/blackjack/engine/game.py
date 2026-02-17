"""Game engine: full blackjack round resolution."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from blackjack.config import RuleConfig
from blackjack.counting.hilo import HiLoCounter
from blackjack.engine.card import Card, Shoe
from blackjack.engine.hand import Hand
from blackjack.strategy.strategy_engine import StrategyEngine
from blackjack.types import Action, DealerRule, Rank


class Outcome(Enum):
    """Result of a single hand."""

    WIN = "win"
    LOSE = "lose"
    PUSH = "push"
    BLACKJACK = "blackjack"
    SURRENDER = "surrender"


@dataclass
class HandResult:
    """Result of a single player hand in a round."""

    outcome: Outcome
    bet: float
    payout: float  # Net profit/loss (positive = player wins)
    player_total: int
    dealer_total: int
    is_doubled: bool
    is_split: bool
    is_surrendered: bool


class GameEngine:
    """Plays complete blackjack rounds.

    Deals cards, handles insurance, player decisions (hit/stand/double/split/surrender),
    dealer play, and payout resolution. All cards are observed by the counter.
    """

    def __init__(
        self,
        shoe: Shoe,
        counter: HiLoCounter,
        strategy: StrategyEngine,
        rules: RuleConfig,
    ):
        self.shoe = shoe
        self.counter = counter
        self.strategy = strategy
        self.rules = rules

    def _deal_card(self) -> Card:
        """Deal a card and have the counter observe it."""
        card = self.shoe.deal()
        self.counter.observe(card)
        return card

    def play_round(self, bet: float) -> list[HandResult]:
        """Play a complete round and return results for each player hand.

        Args:
            bet: The initial wager.

        Returns:
            List of HandResult (one per final hand, including splits).
        """
        # Deal initial cards
        player_hand = Hand()
        player_hand.bet = bet
        dealer_hand = Hand()

        player_hand.add_card(self._deal_card())
        dealer_hand.add_card(self._deal_card())
        player_hand.add_card(self._deal_card())
        dealer_hand.add_card(self._deal_card())

        dealer_upcard = dealer_hand.cards[0]
        dealer_upcard_value = dealer_upcard.value

        # Check for dealer blackjack (peek rule)
        if self.rules.peek and dealer_hand.is_blackjack:
            # Insurance check
            insurance_payout = 0.0
            if dealer_upcard.rank == Rank.ACE:
                if self.strategy.should_take_insurance(self.counter.true_count):
                    # Insurance pays 2:1, costs half the bet
                    insurance_payout = bet  # Win 2:1 on half-bet = net +bet

            if player_hand.is_blackjack:
                # Push on BJ vs BJ
                return [HandResult(
                    outcome=Outcome.PUSH, bet=bet,
                    payout=insurance_payout,
                    player_total=21, dealer_total=21,
                    is_doubled=False, is_split=False, is_surrendered=False,
                )]
            else:
                return [HandResult(
                    outcome=Outcome.LOSE, bet=bet,
                    payout=-bet + insurance_payout,
                    player_total=player_hand.total, dealer_total=21,
                    is_doubled=False, is_split=False, is_surrendered=False,
                )]

        # Player blackjack (dealer doesn't have BJ)
        if player_hand.is_blackjack:
            payout = bet * self.rules.bj_pays
            return [HandResult(
                outcome=Outcome.BLACKJACK, bet=bet, payout=payout,
                player_total=21, dealer_total=dealer_hand.total,
                is_doubled=False, is_split=False, is_surrendered=False,
            )]

        # Insurance decision (when dealer shows Ace, no peek or peek didn't find BJ)
        insurance_payout = 0.0
        if dealer_upcard.rank == Rank.ACE and not self.rules.peek:
            if self.strategy.should_take_insurance(self.counter.true_count):
                insurance_cost = bet * 0.5
                if dealer_hand.is_blackjack:
                    insurance_payout = bet  # +2:1 on half-bet
                else:
                    insurance_payout = -insurance_cost

        # No-peek: check dealer BJ after insurance (ENHC rules)
        if not self.rules.peek and dealer_hand.is_blackjack:
            if player_hand.is_blackjack:
                return [HandResult(
                    outcome=Outcome.PUSH, bet=bet,
                    payout=insurance_payout,
                    player_total=21, dealer_total=21,
                    is_doubled=False, is_split=False, is_surrendered=False,
                )]
            return [HandResult(
                outcome=Outcome.LOSE, bet=bet,
                payout=-bet + insurance_payout,
                player_total=player_hand.total, dealer_total=21,
                is_doubled=False, is_split=False, is_surrendered=False,
            )]

        # Play player hand(s)
        player_hands = self._play_player(player_hand, dealer_upcard_value, num_splits=0)

        # Check if all hands busted or surrendered
        all_resolved = all(
            h.is_busted or h.is_surrendered for h in player_hands
        )

        # Dealer plays if any player hand is still live
        if not all_resolved:
            self._play_dealer(dealer_hand)

        # Resolve payouts
        results: list[HandResult] = []
        for hand in player_hands:
            result = self._resolve_payout(hand, dealer_hand, insurance_payout)
            insurance_payout = 0.0  # Only apply insurance to first hand
            results.append(result)

        return results

    def _play_player(
        self, hand: Hand, dealer_upcard_value: int, num_splits: int
    ) -> list[Hand]:
        """Recursively play a player hand, returning list of final hands."""
        while True:
            # Determine what's allowed
            can_double = (hand.num_cards == 2 and not hand.from_split_aces)
            can_split = (
                hand.is_pair
                and hand.num_cards == 2
                and num_splits < self.rules.max_splits
            )
            # Can't split aces again unless resplit_aces is allowed
            if hand.from_split_aces and not self.rules.resplit_aces:
                can_split = False
            # DAS check: if splitting, can we double after?
            if hand.is_split_hand and not self.rules.das:
                can_double = False
            can_surrender = (
                self.rules.late_surrender
                and hand.num_cards == 2
                and not hand.is_split_hand
            )

            # Split aces: one card each, no further action (unless hit_split_aces)
            if hand.from_split_aces and hand.num_cards == 2 and not self.rules.hit_split_aces:
                return [hand]

            if hand.is_busted or hand.total == 21:
                return [hand]

            action = self.strategy.get_action(
                hand, dealer_upcard_value,
                true_count=self.counter.true_count,
                can_double=can_double,
                can_split=can_split,
                can_surrender=can_surrender,
            )

            if action == Action.STAND:
                return [hand]

            elif action == Action.HIT:
                hand.add_card(self._deal_card())
                if hand.is_busted or hand.total == 21:
                    return [hand]
                # Continue loop

            elif action == Action.DOUBLE:
                hand.bet *= 2
                hand.is_doubled = True
                hand.add_card(self._deal_card())
                return [hand]

            elif action == Action.SURRENDER:
                hand.is_surrendered = True
                return [hand]

            elif action == Action.SPLIT:
                return self._handle_split(hand, dealer_upcard_value, num_splits)

            else:
                # Shouldn't happen after resolution, but treat as stand
                return [hand]

    def _handle_split(
        self, hand: Hand, dealer_upcard_value: int, num_splits: int
    ) -> list[Hand]:
        """Split a pair into two new hands and play each."""
        card1 = hand.cards[0]
        card2 = hand.cards[1]
        is_aces = card1.rank == Rank.ACE

        hand1 = Hand([card1])
        hand1.bet = hand.bet
        hand1.is_split_hand = True
        hand1.from_split_aces = is_aces
        hand1.add_card(self._deal_card())

        hand2 = Hand([card2])
        hand2.bet = hand.bet
        hand2.is_split_hand = True
        hand2.from_split_aces = is_aces
        hand2.add_card(self._deal_card())

        results: list[Hand] = []
        results.extend(self._play_player(hand1, dealer_upcard_value, num_splits + 1))
        results.extend(self._play_player(hand2, dealer_upcard_value, num_splits + 1))
        return results

    def _play_dealer(self, dealer_hand: Hand) -> None:
        """Dealer draws according to H17/S17 rules."""
        while True:
            total = dealer_hand.total
            if total > 17:
                break
            if total == 17:
                if self.rules.dealer_rule == DealerRule.H17 and dealer_hand.is_soft:
                    dealer_hand.add_card(self._deal_card())
                else:
                    break
            else:
                dealer_hand.add_card(self._deal_card())

    def _resolve_payout(
        self, player_hand: Hand, dealer_hand: Hand, insurance_payout: float
    ) -> HandResult:
        """Determine outcome and net payout for one player hand."""
        if player_hand.is_surrendered:
            return HandResult(
                outcome=Outcome.SURRENDER,
                bet=player_hand.bet,
                payout=-player_hand.bet * 0.5 + insurance_payout,
                player_total=player_hand.total,
                dealer_total=dealer_hand.total,
                is_doubled=player_hand.is_doubled,
                is_split=player_hand.is_split_hand,
                is_surrendered=True,
            )

        if player_hand.is_busted:
            return HandResult(
                outcome=Outcome.LOSE,
                bet=player_hand.bet,
                payout=-player_hand.bet + insurance_payout,
                player_total=player_hand.total,
                dealer_total=dealer_hand.total,
                is_doubled=player_hand.is_doubled,
                is_split=player_hand.is_split_hand,
                is_surrendered=False,
            )

        dealer_total = dealer_hand.total
        player_total = player_hand.total
        dealer_busted = dealer_hand.is_busted

        if dealer_busted or player_total > dealer_total:
            outcome = Outcome.WIN
            payout = player_hand.bet + insurance_payout
        elif player_total == dealer_total:
            outcome = Outcome.PUSH
            payout = insurance_payout
        else:
            outcome = Outcome.LOSE
            payout = -player_hand.bet + insurance_payout

        return HandResult(
            outcome=outcome,
            bet=player_hand.bet,
            payout=payout,
            player_total=player_total,
            dealer_total=dealer_total,
            is_doubled=player_hand.is_doubled,
            is_split=player_hand.is_split_hand,
            is_surrendered=False,
        )
