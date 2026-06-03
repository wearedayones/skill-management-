"""Spot trading module — place, cancel, and query spot orders."""
from typing import Optional
from ..client import post, get


def place_order(
    symbol: str,
    side: str,
    order_type: str,
    qty: str,
    price: Optional[str] = None,
    order_link_id: Optional[str] = None,
    time_in_force: str = "GTC",
) -> dict:
    body: dict = {
        "category": "spot",
        "symbol": symbol,
        "side": side.capitalize(),
        "orderType": order_type.capitalize(),
        "qty": qty,
        "timeInForce": time_in_force,
    }
    if price:
        body["price"] = price
    if order_link_id:
        body["orderLinkId"] = order_link_id

    resp = post("/v5/order/create", body)
    _check(resp)
    return resp["result"]


def cancel_order(symbol: str, order_id: str = "", order_link_id: str = "") -> dict:
    body: dict = {"category": "spot", "symbol": symbol}
    if order_id:
        body["orderId"] = order_id
    elif order_link_id:
        body["orderLinkId"] = order_link_id
    else:
        raise ValueError("Provide order_id or order_link_id.")

    resp = post("/v5/order/cancel", body)
    _check(resp)
    return resp["result"]


def cancel_all_orders(symbol: str = "") -> dict:
    body: dict = {"category": "spot"}
    if symbol:
        body["symbol"] = symbol
    resp = post("/v5/order/cancel-all", body)
    _check(resp)
    return resp["result"]


def place_batch_orders(orders: list[dict]) -> dict:
    """Submit up to 20 spot orders in one round-trip."""
    batch = [
        {
            "category": "spot",
            "symbol": o["symbol"],
            "side": o["side"].capitalize(),
            "orderType": o["order_type"].capitalize(),
            "qty": o["qty"],
            "price": o.get("price", ""),
            "timeInForce": o.get("time_in_force", "GTC"),
        }
        for o in orders
    ]
    resp = post("/v5/order/create-batch", {"category": "spot", "request": batch})
    _check(resp)
    return resp["result"]


def _check(resp: dict) -> None:
    if resp.get("retCode") != 0:
        raise RuntimeError(f"Bybit API error {resp['retCode']}: {resp.get('retMsg')}")
