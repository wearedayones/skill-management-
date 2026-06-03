"""Earn module — staking, flexible savings, structured products."""
from ..client import get, post


def get_savings_products(coin: str = "") -> dict:
    params = {}
    if coin:
        params["coin"] = coin
    resp = get("/v5/earn/savings/product/list", params)
    _check(resp)
    return resp["result"]


def get_staking_products(coin: str = "") -> dict:
    params = {}
    if coin:
        params["coin"] = coin
    resp = get("/v5/earn/staking/product/list", params)
    _check(resp)
    return resp["result"]


def purchase_savings(product_id: str, amount: str, order_link_id: str = "") -> dict:
    body: dict = {"productId": product_id, "amount": amount}
    if order_link_id:
        body["orderLinkId"] = order_link_id
    resp = post("/v5/earn/savings/purchase", body)
    _check(resp)
    return resp["result"]


def redeem_savings(product_id: str, order_link_id: str = "") -> dict:
    body: dict = {"productId": product_id}
    if order_link_id:
        body["orderLinkId"] = order_link_id
    resp = post("/v5/earn/savings/redeem", body)
    _check(resp)
    return resp["result"]


def get_earn_orders(product_type: str = "savings", limit: int = 20) -> dict:
    resp = get("/v5/earn/order/list", {"productType": product_type, "limit": limit})
    _check(resp)
    return resp["result"]


def _check(resp: dict) -> None:
    if resp.get("retCode") != 0:
        raise RuntimeError(f"Bybit API error {resp['retCode']}: {resp.get('retMsg')}")
