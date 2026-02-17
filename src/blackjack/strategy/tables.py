"""Complete basic strategy tables for H17 and S17 rule sets.

Tables are keyed by (player_total_or_pair_value, dealer_upcard_value).
Dealer upcard is the blackjack value: 2-10 for number/face, 11 for Ace.

Actions use composite notation:
  H=Hit, S=Stand, D=Double, P=Split, R=Surrender
  Dh=Double else Hit, Ds=Double else Stand
  Rh=Surrender else Hit, Rs=Surrender else Stand
  Ph=Split if DAS else Hit
"""

from blackjack.types import Action

H = Action.HIT
S = Action.STAND
D = Action.DOUBLE
P = Action.SPLIT
R = Action.SURRENDER
Dh = Action.DOUBLE_ELSE_HIT
Ds = Action.DOUBLE_ELSE_STAND
Rh = Action.SURRENDER_ELSE_HIT
Rs = Action.SURRENDER_ELSE_STAND
Ph = Action.SPLIT_ELSE_HIT

# ─── H17 (Dealer Hits Soft 17) ───────────────────────────────────────────────
# Dealer upcard:        2    3    4    5    6    7    8    9   10   A(11)

H17_HARD: dict[tuple[int, int], Action] = {}
_h17_hard_data: dict[int, list[Action]] = {
    5:  [H,  H,  H,  H,  H,  H,  H,  H,  H,  H ],
    6:  [H,  H,  H,  H,  H,  H,  H,  H,  H,  H ],
    7:  [H,  H,  H,  H,  H,  H,  H,  H,  H,  H ],
    8:  [H,  H,  H,  H,  H,  H,  H,  H,  H,  H ],
    9:  [H,  Dh, Dh, Dh, Dh, H,  H,  H,  H,  H ],
    10: [Dh, Dh, Dh, Dh, Dh, Dh, Dh, Dh, H,  H ],
    11: [Dh, Dh, Dh, Dh, Dh, Dh, Dh, Dh, Dh, Dh],
    12: [H,  H,  S,  S,  S,  H,  H,  H,  H,  H ],
    13: [S,  S,  S,  S,  S,  H,  H,  H,  H,  H ],
    14: [S,  S,  S,  S,  S,  H,  H,  H,  H,  H ],
    15: [S,  S,  S,  S,  S,  H,  H,  H,  Rh, Rh],
    16: [S,  S,  S,  S,  S,  H,  H,  Rh, Rh, Rh],
    17: [S,  S,  S,  S,  S,  S,  S,  S,  S,  Rs],
    18: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
    19: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
    20: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
    21: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
}
_dealer_upcards = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
for total, actions in _h17_hard_data.items():
    for upcard, action in zip(_dealer_upcards, actions):
        H17_HARD[(total, upcard)] = action

# Soft totals (ace counted as 11): A+2=13, A+3=14, ..., A+9=20
H17_SOFT: dict[tuple[int, int], Action] = {}
_h17_soft_data: dict[int, list[Action]] = {
    13: [H,  H,  H,  Dh, Dh, H,  H,  H,  H,  H ],
    14: [H,  H,  H,  Dh, Dh, H,  H,  H,  H,  H ],
    15: [H,  H,  Dh, Dh, Dh, H,  H,  H,  H,  H ],
    16: [H,  H,  Dh, Dh, Dh, H,  H,  H,  H,  H ],
    17: [H,  Dh, Dh, Dh, Dh, H,  H,  H,  H,  H ],
    18: [Ds, Ds, Ds, Ds, Ds, S,  S,  H,  H,  H ],
    19: [S,  S,  S,  S,  Ds, S,  S,  S,  S,  S ],
    20: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
    21: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
}
for total, actions in _h17_soft_data.items():
    for upcard, action in zip(_dealer_upcards, actions):
        H17_SOFT[(total, upcard)] = action

# Pair splits: keyed by pair card value (2-10, 11=Ace)
H17_PAIR: dict[tuple[int, int], Action] = {}
_h17_pair_data: dict[int, list[Action]] = {
    2:  [Ph, Ph, P,  P,  P,  P,  H,  H,  H,  H ],
    3:  [Ph, Ph, P,  P,  P,  P,  H,  H,  H,  H ],
    4:  [H,  H,  H,  Ph, Ph, H,  H,  H,  H,  H ],
    5:  [Dh, Dh, Dh, Dh, Dh, Dh, Dh, Dh, H,  H ],
    6:  [Ph, P,  P,  P,  P,  H,  H,  H,  H,  H ],
    7:  [P,  P,  P,  P,  P,  P,  H,  H,  H,  H ],
    8:  [P,  P,  P,  P,  P,  P,  P,  P,  P,  P ],
    9:  [P,  P,  P,  P,  P,  S,  P,  P,  S,  S ],
    10: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
    11: [P,  P,  P,  P,  P,  P,  P,  P,  P,  P ],
}
for pv, actions in _h17_pair_data.items():
    for upcard, action in zip(_dealer_upcards, actions):
        H17_PAIR[(pv, upcard)] = action


# ─── S17 (Dealer Stands on All 17s) ──────────────────────────────────────────

S17_HARD: dict[tuple[int, int], Action] = {}
_s17_hard_data: dict[int, list[Action]] = {
    5:  [H,  H,  H,  H,  H,  H,  H,  H,  H,  H ],
    6:  [H,  H,  H,  H,  H,  H,  H,  H,  H,  H ],
    7:  [H,  H,  H,  H,  H,  H,  H,  H,  H,  H ],
    8:  [H,  H,  H,  H,  H,  H,  H,  H,  H,  H ],
    9:  [H,  Dh, Dh, Dh, Dh, H,  H,  H,  H,  H ],
    10: [Dh, Dh, Dh, Dh, Dh, Dh, Dh, Dh, H,  H ],
    11: [Dh, Dh, Dh, Dh, Dh, Dh, Dh, Dh, Dh, Dh],
    12: [H,  H,  S,  S,  S,  H,  H,  H,  H,  H ],
    13: [S,  S,  S,  S,  S,  H,  H,  H,  H,  H ],
    14: [S,  S,  S,  S,  S,  H,  H,  H,  H,  H ],
    15: [S,  S,  S,  S,  S,  H,  H,  H,  Rh, H ],
    16: [S,  S,  S,  S,  S,  H,  H,  Rh, Rh, Rh],
    17: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
    18: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
    19: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
    20: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
    21: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
}
for total, actions in _s17_hard_data.items():
    for upcard, action in zip(_dealer_upcards, actions):
        S17_HARD[(total, upcard)] = action

S17_SOFT: dict[tuple[int, int], Action] = {}
_s17_soft_data: dict[int, list[Action]] = {
    13: [H,  H,  H,  Dh, Dh, H,  H,  H,  H,  H ],
    14: [H,  H,  H,  Dh, Dh, H,  H,  H,  H,  H ],
    15: [H,  H,  Dh, Dh, Dh, H,  H,  H,  H,  H ],
    16: [H,  H,  Dh, Dh, Dh, H,  H,  H,  H,  H ],
    17: [H,  Dh, Dh, Dh, Dh, H,  H,  H,  H,  H ],
    18: [S,  Ds, Ds, Ds, Ds, S,  S,  H,  H,  H ],
    19: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
    20: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
    21: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
}
for total, actions in _s17_soft_data.items():
    for upcard, action in zip(_dealer_upcards, actions):
        S17_SOFT[(total, upcard)] = action

S17_PAIR: dict[tuple[int, int], Action] = {}
_s17_pair_data: dict[int, list[Action]] = {
    2:  [Ph, Ph, P,  P,  P,  P,  H,  H,  H,  H ],
    3:  [Ph, Ph, P,  P,  P,  P,  H,  H,  H,  H ],
    4:  [H,  H,  H,  Ph, Ph, H,  H,  H,  H,  H ],
    5:  [Dh, Dh, Dh, Dh, Dh, Dh, Dh, Dh, H,  H ],
    6:  [Ph, P,  P,  P,  P,  H,  H,  H,  H,  H ],
    7:  [P,  P,  P,  P,  P,  P,  H,  H,  H,  H ],
    8:  [P,  P,  P,  P,  P,  P,  P,  P,  P,  P ],
    9:  [P,  P,  P,  P,  P,  S,  P,  P,  S,  S ],
    10: [S,  S,  S,  S,  S,  S,  S,  S,  S,  S ],
    11: [P,  P,  P,  P,  P,  P,  P,  P,  P,  P ],
}
for pv, actions in _s17_pair_data.items():
    for upcard, action in zip(_dealer_upcards, actions):
        S17_PAIR[(pv, upcard)] = action
