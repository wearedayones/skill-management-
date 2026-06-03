"""Derivatives module — perpetuals, options, conditional orders, leverage."""
from typing import Optional
from ..client import post, get


def place_order(
    symbol: str,
    side: str,
    order_type: str,
    qty: str,
    category: str = "linear",
    price: Optional[str] = None,
    tp: Optional[str] = None,
    sl: Optional[str] = None,
    reduce_only: bool = False,
    position_idx: int = 0,
    order_link_id: Optional[str] = None,
    time_in_force: str = "GTC",
) -> dict:
    body: dict = {
        "category": category,
        "symbol": symbol,
        "side": side.capitalize(),
        "orderType": order_type.capitalize(),
        "qty": qty,
        "timeInForce": time_in_force,
        "positionIdx": position_idx,
        "reduceOnly": reduce_only,
    }
    if price:
        body["price"] = price
    if tp:
        body["takeProfit"] = tp
    if sl:
        body["stopLoss"] = sl
    if order_link_id:
        body["orderLinkId"] = order_link_id

    resp = post("/v5/order/create", body)
    _check_with_hedge_retry(resp, body)
    return resp["result"]


def cancel_order(
    symbol: str,
    category: str = "linear",
    order_id: str = "",
    order_link_id: str = "",
) -> dict:
    body: dict = {"category": category, "symbol": symbol}
    if order_id:
        body["orderId"] = order_id
    elif order_link_id:
        body["orderLinkId"] = order_link_id
    else:
        raise ValueError("Provide order_id or order_link_id.")
    resp = post("/v5/order/cancel", body)
    _check(resp)
    return resp["result"]


def set_leverage(symbol: str, buy_leverage: str, sell_leverage: str, category: str = "linear") -> dict:
    resp = post("/v5/position/set-leverage", {
        "category": category,
        "symbol": symbol,
        "buyLeverage": buy_leverage,
        "sellLeverage": sell_leverage,
    })
    _check(resp)
    return resp["result"]


def set_trading_stop(
    symbol: str,
    category: str = "linear",
    take_profit: Optional[str] = None,
    stop_loss: Optional[str] = None,
    position_idx: int = 0,
) -> dict:
    body: dict = {"category": category, "symbol": symbol, "positionIdx": position_idx}
    if take_profit:
        body["takeProfit"] = take_profit
    if stop_loss:
        body["stopLoss"] = stop_loss
    resp = post("/v5/position/trading-stop", body)
    _check(resp)
    return resp["result"]


def _check(resp: dict) -> None:
    if resp.get("retCode") != 0:
        raise RuntimeError(f"Bybit API error {resp['retCode']}: {resp.get('retMsg')}")


def _check_with_hedge_retry(resp: dict, body: dict) -> None:
    """Auto-retry with positionIdx=1 when hedge mode returns retCode 10001."""
    if resp.get("retCode") == 10001 and body.get("positionIdx") == 0:
        body["positionIdx"] = 1
        from ..client import post as _post
        retry = _post("/v5/order/create", body)
        if retry.get("retCode") == 0:
            resp.update(retry)
            return
    _check(resp)
