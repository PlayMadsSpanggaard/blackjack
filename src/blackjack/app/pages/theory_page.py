"""Theory tab: mathematical explanations, formulas, and references."""

from __future__ import annotations

import streamlit as st

from blackjack.config import RuleConfig


def render(rules: RuleConfig) -> None:
    st.header("Mathematical Theory")

    # Basic Strategy
    with st.expander("Basic Strategy Derivation", expanded=True):
        st.markdown("""
        **Basic strategy** is the mathematically optimal set of playing decisions for
        a blackjack player who is not counting cards. It is derived by computing the
        expected value (EV) of every possible action for every possible player hand
        versus every possible dealer upcard.

        For each situation, the action with the highest EV is selected. The computation
        requires evaluating all possible outcomes given the remaining deck composition
        (assumed to be the full shoe for basic strategy).

        The expected value of standing is computed by enumerating all possible dealer
        final hands given the upcard. The expected value of hitting requires recursive
        evaluation for each possible draw card.
        """)

        st.latex(r"EV_{\text{stand}} = \sum_{d=17}^{21} P(\text{dealer}=d) \cdot R(p, d) + P(\text{dealer bust}) \cdot (+1)")
        st.latex(r"EV_{\text{hit}} = \sum_{c \in \text{cards}} P(c) \cdot EV^*(p + c)")

        st.markdown("""
        where $R(p, d)$ is the payout (+1, -1, or 0) for player total $p$ vs dealer total $d$,
        and $EV^*(p + c)$ is the optimal EV after drawing card $c$ (recursively evaluated).

        **Sources:** Thorp, E.O. (1966). *Beat the Dealer*. Griffin, P.A. (1999). *The Theory of Blackjack*.
        """)

    # Hi-Lo System
    with st.expander("Hi-Lo Counting System"):
        st.markdown("""
        The **Hi-Lo system** (Harvey Dubner, 1963; refined by Stanford Wong) assigns tags to each card:

        | Cards | Tag |
        |-------|-----|
        | 2, 3, 4, 5, 6 | +1 |
        | 7, 8, 9 | 0 |
        | 10, J, Q, K, A | -1 |

        The **running count (RC)** is the sum of all observed card tags.
        The **true count (TC)** normalizes by decks remaining:
        """)

        st.latex(r"TC = \frac{RC}{\text{decks remaining}}")

        st.markdown("""
        Decks remaining is estimated as $\\text{cards remaining} / 52$, with a minimum of 0.5
        to avoid division instability.

        For index comparisons, TC is **truncated** (floored toward zero) per the Schlesinger convention.

        **Sources:** Wong, S. (1994). *Professional Blackjack*. Schlesinger, D. (2005). *Blackjack Attack*.
        """)

    # Edge Estimation
    with st.expander("Edge Estimation"):
        st.markdown("""
        The player's edge at a given true count is approximated by:
        """)

        st.latex(r"\text{edge} = \text{base\_edge} + TC \times 0.005")

        st.markdown("""
        where **base_edge** is the house edge for a basic strategy player (depends on rules),
        and each unit of true count shifts the edge by approximately **0.5%** in the player's favor.

        This linear approximation holds well for TC values between -5 and +10 and is
        supported by Griffin's simulation studies.

        **Sources:** Griffin, P.A. (1999). *The Theory of Blackjack*.
        """)

    # Kelly Criterion
    with st.expander("Kelly Criterion for Bet Sizing"):
        st.markdown("""
        The **Kelly criterion** determines the optimal fraction of bankroll to wager
        to maximize the long-run growth rate of wealth:
        """)

        st.latex(r"f^* = \frac{\text{edge}}{\text{variance}}")

        st.markdown("""
        For blackjack, the variance per hand is approximately **1.32** (Griffin).
        The optimal bet is:
        """)

        st.latex(r"\text{bet} = f^* \times \text{bankroll} = \frac{\text{edge}}{1.32} \times \text{bankroll}")

        st.markdown("""
        In practice, a **fractional Kelly** strategy is used (typically 50% or less)
        to reduce variance and risk of ruin:
        """)

        st.latex(r"\text{bet} = k \cdot \frac{\text{edge}}{1.32} \times \text{bankroll}, \quad k \in (0, 1]")

        st.markdown("""
        The bet is then clamped to [min_bet, max_bet] and rounded to the nearest unit.

        **Sources:** Kelly, J.L. (1956). "A New Interpretation of Information Rate."
        Thorp, E.O. (1966). *Beat the Dealer*. Griffin, P.A. (1999). *The Theory of Blackjack*.
        """)

    # Illustrious 18 + Fab 4
    with st.expander("Illustrious 18 & Fab 4 Deviations"):
        st.markdown("""
        Don Schlesinger identified the **Illustrious 18**: the 18 most valuable basic
        strategy deviations ranked by expected gain. These index plays capture the
        majority (~80%) of the total value available from all possible deviations.

        Each deviation specifies a **true count index** at which the player should
        deviate from basic strategy. The direction indicates whether to deviate when
        TC >= index (e.g., "stand instead of hit") or TC <= index (e.g., "hit instead of stand").

        **Key deviations (ranked by value):**

        | # | Play | BS Action | Deviation | Index |
        |---|------|-----------|-----------|-------|
        | 1 | Insurance | Decline | Take | >= +3 |
        | 2 | 16 vs 10 | Hit | Stand | >= 0 |
        | 3 | 15 vs 10 | Hit | Stand | >= +4 |
        | 4 | 10 vs 10 | Hit | Double | >= +4 |
        | 5 | 12 vs 3 | Hit | Stand | >= +2 |
        | 6 | 12 vs 2 | Hit | Stand | >= +3 |

        The **Fab 4** are the four most valuable late surrender deviations:

        | Play | Index |
        |------|-------|
        | 14 vs 10 | Surrender >= +3 |
        | 15 vs 10 | Surrender >= 0 |
        | 15 vs 9 | Surrender >= +2 |
        | 15 vs A | Surrender >= +1 |

        **Sources:** Schlesinger, D. (2005). *Blackjack Attack: Playing the Pros' Way*.
        """)

    # Risk of Ruin
    with st.expander("Risk of Ruin"):
        st.markdown("""
        **Risk of Ruin (RoR)** is the probability that a player's bankroll will reach zero
        before growing indefinitely. For a positive-edge game:
        """)

        st.latex(r"\text{RoR} \approx e^{-2 \cdot \frac{\text{edge}}{\text{avg\_bet}} \cdot \frac{B}{\sigma^2}}")

        st.markdown("""
        where $B$ is the initial bankroll and $\\sigma^2$ is the variance per hand.

        Key factors affecting RoR:
        - **Larger bankroll** → lower RoR
        - **Larger bet spread** → higher variance → higher RoR
        - **Fractional Kelly** → reduces RoR significantly vs full Kelly
        - **Higher penetration** → more positive-count hands → lower RoR

        **Sources:** Schlesinger, D. (2005). *Blackjack Attack*. Griffin, P.A. (1999). *The Theory of Blackjack*.
        """)

    # References
    st.subheader("References")
    st.markdown("""
    1. Thorp, E.O. (1966). *Beat the Dealer: A Winning Strategy for the Game of Twenty-One*. Vintage Books.
    2. Griffin, P.A. (1999). *The Theory of Blackjack: The Compleat Card Counter's Guide to the Casino Game of 21*. 6th ed. Huntington Press.
    3. Wong, S. (1994). *Professional Blackjack*. Pi Yee Press.
    4. Schlesinger, D. (2005). *Blackjack Attack: Playing the Pros' Way*. 3rd ed. RGE Publishing.
    5. Kelly, J.L. (1956). "A New Interpretation of Information Rate." *Bell System Technical Journal*, 35(4), 917-926.
    6. Dubner, H. (1963). Presentation at the Fall Joint Computer Conference, Las Vegas.
    """)
