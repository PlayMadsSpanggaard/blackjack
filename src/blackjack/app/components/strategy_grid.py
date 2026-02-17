"""HTML strategy table with color-coded action cells."""

from __future__ import annotations

from blackjack.config import RuleConfig
from blackjack.strategy.deviations import ALL_DEVIATIONS, Deviation, Direction
from blackjack.types import Action, DealerRule, HandType

# Color map for actions
ACTION_COLORS = {
    Action.HIT: "#ef4444",           # Red
    Action.STAND: "#22c55e",         # Green
    Action.DOUBLE: "#3b82f6",        # Blue
    Action.SPLIT: "#eab308",         # Yellow
    Action.SURRENDER: "#f97316",     # Orange
    Action.DOUBLE_ELSE_HIT: "#60a5fa",    # Light blue
    Action.DOUBLE_ELSE_STAND: "#93c5fd",  # Lighter blue
    Action.SURRENDER_ELSE_HIT: "#fb923c", # Light orange
    Action.SURRENDER_ELSE_STAND: "#fdba74",
    Action.SPLIT_ELSE_HIT: "#fde047",     # Light yellow
}

ACTION_LABELS = {
    Action.HIT: "H",
    Action.STAND: "S",
    Action.DOUBLE: "D",
    Action.SPLIT: "P",
    Action.SURRENDER: "R",
    Action.DOUBLE_ELSE_HIT: "Dh",
    Action.DOUBLE_ELSE_STAND: "Ds",
    Action.SURRENDER_ELSE_HIT: "Rh",
    Action.SURRENDER_ELSE_STAND: "Rs",
    Action.SPLIT_ELSE_HIT: "Ph",
}

DEALER_LABELS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "A"]
DEALER_VALUES = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]


def _find_deviation(
    hand_type: HandType, player_value: int, dealer_upcard: int
) -> Deviation | None:
    """Find a deviation for a specific cell."""
    for dev in ALL_DEVIATIONS:
        if (dev.hand_type == hand_type
                and dev.player_value == player_value
                and dev.dealer_upcard == dealer_upcard):
            return dev
    return None


def _build_table_html(
    title: str,
    table: dict[tuple[int, int], Action],
    row_labels: list[str],
    row_values: list[int],
    hand_type: HandType,
    show_deviations: bool = False,
) -> str:
    """Build an HTML table with colored cells."""
    html = f"<h4>{title}</h4>"
    html += '<table style="border-collapse:collapse;text-align:center;font-size:13px;">'
    # Header
    html += "<tr><th style='padding:4px 8px;'></th>"
    for dl in DEALER_LABELS:
        html += f"<th style='padding:4px 8px;'>{dl}</th>"
    html += "</tr>"

    for label, pv in zip(row_labels, row_values):
        html += f"<tr><td style='padding:4px 8px;font-weight:bold;'>{label}</td>"
        for dv, dl in zip(DEALER_VALUES, DEALER_LABELS):
            action = table.get((pv, dv), Action.STAND)
            color = ACTION_COLORS.get(action, "#9ca3af")
            text = ACTION_LABELS.get(action, "?")

            # Check for deviation overlay
            dev_text = ""
            if show_deviations:
                dev = _find_deviation(hand_type, pv, dv)
                if dev is not None:
                    sign = ">=" if dev.direction == Direction.GTE else "<="
                    dev_text = f"<br><span style='font-size:9px;'>{sign}{dev.index}</span>"

            border = "1px solid #e5e7eb"
            if dev_text:
                border = "2px solid #000"

            html += (
                f"<td style='padding:4px 8px;background:{color};color:#fff;"
                f"border:{border};'>{text}{dev_text}</td>"
            )
        html += "</tr>"

    html += "</table>"
    return html


def render_hard_table(
    table: dict[tuple[int, int], Action], show_deviations: bool = False
) -> str:
    row_labels = [str(i) for i in range(5, 22)]
    row_values = list(range(5, 22))
    return _build_table_html("Hard Totals", table, row_labels, row_values, HandType.HARD, show_deviations)


def render_soft_table(
    table: dict[tuple[int, int], Action], show_deviations: bool = False
) -> str:
    row_labels = [f"A,{i-11}" for i in range(13, 22)]
    row_values = list(range(13, 22))
    return _build_table_html("Soft Totals", table, row_labels, row_values, HandType.SOFT, show_deviations)


def render_pair_table(
    table: dict[tuple[int, int], Action], show_deviations: bool = False
) -> str:
    row_labels = ["2,2", "3,3", "4,4", "5,5", "6,6", "7,7", "8,8", "9,9", "10,10", "A,A"]
    row_values = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
    return _build_table_html("Pair Splitting", table, row_labels, row_values, HandType.PAIR, show_deviations)
