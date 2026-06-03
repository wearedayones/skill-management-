"""
Anthropic-format tool definitions for the Bybit AI agent skill.

Pass TOOL_DEFINITIONS to `tools=` in any claude client.messages.create() call.
Map incoming tool_use blocks to handlers via dispatch().
"""
from typing import Any
from . import modules

TOOL_DEFINITIONS: list[dict] = [
    # ── Market ────────────────────────────────────────────────────────────────
    {
        "name": "bybit_get_price",
        "description": "Get the current ticker price for a trading symbol.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string", "description": "e.g. BTCUSDT"},
                "category": {
                    "type": "string",
                    "enum": ["spot", "linear", "inverse", "option"],
                    "description": "Market category (default: spot)",
                },
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "bybit_get_orderbook",
        "description": "Fetch order book bids and asks for a symbol.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "category": {"type": "string", "enum": ["spot", "linear", "inverse", "option"]},
                "limit": {"type": "integer", "description": "Depth per side (1-200, default 25)"},
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "bybit_get_klines",
        "description": "Retrieve OHLCV candlestick data.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "interval": {
                    "type": "string",
                    "description": "1 3 5 15 30 60 120 240 360 720 D W M",
                },
                "category": {"type": "string", "enum": ["spot", "linear", "inverse"]},
                "limit": {"type": "integer", "description": "Number of bars (default 200, max 1000)"},
            },
            "required": ["symbol", "interval"],
        },
    },
    {
        "name": "bybit_get_funding_rate",
        "description": "Get the latest funding rate for a perpetual contract.",
        "input_schema": {
            "type": "object",
            "properties": {"symbol": {"type": "string"}},
            "required": ["symbol"],
        },
    },
    # ── Account ────────────────────────────────────────────────────────────────
    {
        "name": "bybit_get_wallet_balance",
        "description": "Retrieve account wallet balance and equity.",
        "input_schema": {
            "type": "object",
            "properties": {
                "account_type": {
                    "type": "string",
                    "enum": ["UNIFIED", "CONTRACT", "SPOT"],
                    "description": "Account type (default UNIFIED)",
                }
            },
        },
    },
    {
        "name": "bybit_get_open_orders",
        "description": "List currently open/pending orders.",
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "enum": ["spot", "linear", "inverse", "option"]},
                "symbol": {"type": "string", "description": "Filter by symbol (optional)"},
            },
        },
    },
    {
        "name": "bybit_get_order_history",
        "description": "Retrieve past order history.",
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "enum": ["spot", "linear", "inverse", "option"]},
                "symbol": {"type": "string"},
                "limit": {"type": "integer", "description": "Number of records (default 20)"},
            },
        },
    },
    {
        "name": "bybit_get_positions",
        "description": "List open derivative positions.",
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "enum": ["linear", "inverse", "option"]},
                "symbol": {"type": "string", "description": "Filter by symbol (optional)"},
            },
        },
    },
    # ── Spot trading ──────────────────────────────────────────────────────────
    {
        "name": "bybit_place_spot_order",
        "description": "Place a spot buy or sell order (requires CONFIRM on mainnet).",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "side": {"type": "string", "enum": ["Buy", "Sell"]},
                "order_type": {"type": "string", "enum": ["Limit", "Market"]},
                "qty": {"type": "string", "description": "Order quantity"},
                "price": {"type": "string", "description": "Limit price (required for Limit orders)"},
                "confirmed": {
                    "type": "boolean",
                    "description": "Set to true only after the user typed CONFIRM.",
                },
            },
            "required": ["symbol", "side", "order_type", "qty"],
        },
    },
    {
        "name": "bybit_cancel_spot_order",
        "description": "Cancel a spot order by orderId or orderLinkId.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "order_id": {"type": "string"},
                "order_link_id": {"type": "string"},
            },
            "required": ["symbol"],
        },
    },
    # ── Derivatives trading ───────────────────────────────────────────────────
    {
        "name": "bybit_place_derivative_order",
        "description": "Place a perpetual/options order (requires CONFIRM on mainnet).",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "side": {"type": "string", "enum": ["Buy", "Sell"]},
                "order_type": {"type": "string", "enum": ["Limit", "Market"]},
                "qty": {"type": "string"},
                "category": {"type": "string", "enum": ["linear", "inverse", "option"]},
                "price": {"type": "string"},
                "take_profit": {"type": "string"},
                "stop_loss": {"type": "string"},
                "reduce_only": {"type": "boolean"},
                "confirmed": {"type": "boolean"},
            },
            "required": ["symbol", "side", "order_type", "qty"],
        },
    },
    {
        "name": "bybit_set_leverage",
        "description": "Set leverage for a derivatives position.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "buy_leverage": {"type": "string", "description": "e.g. '10'"},
                "sell_leverage": {"type": "string"},
                "category": {"type": "string", "enum": ["linear", "inverse"]},
            },
            "required": ["symbol", "buy_leverage", "sell_leverage"],
        },
    },
    # ── Earn ──────────────────────────────────────────────────────────────────
    {
        "name": "bybit_get_earn_products",
        "description": "Browse available savings or staking products.",
        "input_schema": {
            "type": "object",
            "properties": {
                "product_type": {"type": "string", "enum": ["savings", "staking"]},
                "coin": {"type": "string", "description": "Filter by coin (optional)"},
            },
        },
    },
]


def dispatch(tool_name: str, tool_input: dict) -> Any:
    """
    Route a tool_use block to the correct handler.

    Returns a plain Python value (dict/list/str) that will be
    serialised and returned as the tool_result content.
    """
    handlers: dict[str, Any] = {
        # Market
        "bybit_get_price": lambda i: modules.market.get_price(
            i["symbol"], i.get("category", "spot")
        ),
        "bybit_get_orderbook": lambda i: modules.market.get_orderbook(
            i["symbol"], i.get("category", "spot"), i.get("limit", 25)
        ),
        "bybit_get_klines": lambda i: modules.market.get_klines(
            i["symbol"], i["interval"], i.get("category", "spot"), i.get("limit", 200)
        ),
        "bybit_get_funding_rate": lambda i: modules.market.get_funding_rate(i["symbol"]),
        # Account
        "bybit_get_wallet_balance": lambda i: modules.account.get_wallet_balance(
            i.get("account_type", "UNIFIED")
        ),
        "bybit_get_open_orders": lambda i: modules.account.get_open_orders(
            i.get("category", "spot"), i.get("symbol", "")
        ),
        "bybit_get_order_history": lambda i: modules.account.get_order_history(
            i.get("category", "spot"), i.get("symbol", ""), i.get("limit", 20)
        ),
        "bybit_get_positions": lambda i: modules.account.get_positions(
            i.get("category", "linear"), i.get("symbol", "")
        ),
        # Spot
        "bybit_place_spot_order": _handle_place_spot,
        "bybit_cancel_spot_order": lambda i: modules.spot.cancel_order(
            i["symbol"], i.get("order_id", ""), i.get("order_link_id", "")
        ),
        # Derivatives
        "bybit_place_derivative_order": _handle_place_derivative,
        "bybit_set_leverage": lambda i: modules.derivatives.set_leverage(
            i["symbol"], i["buy_leverage"], i["sell_leverage"], i.get("category", "linear")
        ),
        # Earn
        "bybit_get_earn_products": _handle_earn_products,
    }

    handler = handlers.get(tool_name)
    if handler is None:
        raise ValueError(f"Unknown tool: {tool_name!r}")
    return handler(tool_input)


def _handle_place_spot(i: dict) -> Any:
    from .confirmation import is_mainnet, build_confirmation_card, ConfirmationRequired
    if is_mainnet() and not i.get("confirmed"):
        card = build_confirmation_card(
            action="Place Spot Order",
            symbol=i["symbol"],
            side=i["side"],
            qty=i["qty"],
            order_type=i["order_type"],
            price=i.get("price"),
        )
        raise ConfirmationRequired(card)
    return modules.spot.place_order(
        symbol=i["symbol"],
        side=i["side"],
        order_type=i["order_type"],
        qty=i["qty"],
        price=i.get("price"),
    )


def _handle_place_derivative(i: dict) -> Any:
    from .confirmation import is_mainnet, build_confirmation_card, ConfirmationRequired
    if is_mainnet() and not i.get("confirmed"):
        card = build_confirmation_card(
            action="Place Derivative Order",
            symbol=i["symbol"],
            side=i["side"],
            qty=i["qty"],
            order_type=i["order_type"],
            price=i.get("price"),
            tp=i.get("take_profit"),
            sl=i.get("stop_loss"),
        )
        raise ConfirmationRequired(card)
    return modules.derivatives.place_order(
        symbol=i["symbol"],
        side=i["side"],
        order_type=i["order_type"],
        qty=i["qty"],
        category=i.get("category", "linear"),
        price=i.get("price"),
        tp=i.get("take_profit"),
        sl=i.get("stop_loss"),
        reduce_only=i.get("reduce_only", False),
    )


def _handle_earn_products(i: dict) -> Any:
    ptype = i.get("product_type", "savings")
    coin = i.get("coin", "")
    if ptype == "staking":
        return modules.earn.get_staking_products(coin)
    return modules.earn.get_savings_products(coin)
