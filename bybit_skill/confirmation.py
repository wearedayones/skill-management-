"""Trade confirmation flow for mainnet write operations."""
import os
from typing import Any, Optional


LARGE_ORDER_BALANCE_PCT = 0.20
LARGE_ORDER_USD = 10_000.0


class ConfirmationRequired(Exception):
    """Raised when an operation needs user confirmation before proceeding."""
    def __init__(self, card: str):
        self.card = card
        super().__init__(card)


def is_mainnet() -> bool:
    return os.getenv("BYBIT_ENV", "mainnet").lower() != "testnet"


def build_confirmation_card(
    action: str,
    symbol: str,
    side: str,
    qty: str,
    order_type: str,
    price: Optional[str] = None,
    estimated_usd: Optional[float] = None,
    tp: Optional[str] = None,
    sl: Optional[str] = None,
    account_balance_usd: Optional[float] = None,
) -> str:
    lines = [
        "┌─────────────────────────────────────┐",
        "│        ⚠  TRADE CONFIRMATION  ⚠      │",
        "├─────────────────────────────────────┤",
        f"│  Action     : {action:<22} │",
        f"│  Symbol     : {symbol:<22} │",
        f"│  Side       : {side:<22} │",
        f"│  Quantity   : {qty:<22} │",
        f"│  Type       : {order_type:<22} │",
    ]
    if price:
        lines.append(f"│  Price      : {price:<22} │")
    if estimated_usd is not None:
        lines.append(f"│  Est. Value : ${estimated_usd:<21.2f} │")
    if tp:
        lines.append(f"│  Take Profit: {tp:<22} │")
    if sl:
        lines.append(f"│  Stop Loss  : {sl:<22} │")

    lines.append("├─────────────────────────────────────┤")
    lines.append("│  Network : [MAINNET]                 │")

    warning = ""
    if estimated_usd is not None:
        if estimated_usd >= LARGE_ORDER_USD:
            warning = "  ⚠ LARGE ORDER (> $10,000)"
        elif account_balance_usd and estimated_usd >= account_balance_usd * LARGE_ORDER_BALANCE_PCT:
            warning = "  ⚠ LARGE ORDER (> 20% balance)"
    if warning:
        lines.append(f"│{warning:<38} │")

    lines += [
        "├─────────────────────────────────────┤",
        '│  Type "CONFIRM" to execute.          │',
        "└─────────────────────────────────────┘",
    ]
    return "\n".join(lines)


def check_confirmation(user_input: Any) -> bool:
    """Return True if user_input is an explicit CONFIRM."""
    if isinstance(user_input, str):
        return user_input.strip().upper() == "CONFIRM"
    return False


def require_confirmation(card: str) -> None:
    """Raise ConfirmationRequired so the calling agent can surface the card."""
    raise ConfirmationRequired(card)
