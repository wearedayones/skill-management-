"""Account module — balances, order history, transfers."""
from ..client import get, post


def get_wallet_balance(account_type: str = "UNIFIED") -> dict:
    resp = get("/v5/account/wallet-balance", {"accountType": account_type})
    _check(resp)
    accounts = resp["result"]["list"]
    if not accounts:
        return {"account_type": account_type, "coins": [], "total_equity_usd": "0"}
    acct = accounts[0]
    return {
        "account_type": acct.get("accountType"),
        "total_equity_usd": acct.get("totalEquity"),
        "total_wallet_balance_usd": acct.get("totalWalletBalance"),
        "total_margin_balance_usd": acct.get("totalMarginBalance"),
        "coins": [
            {
                "coin": c["coin"],
                "wallet_balance": c["walletBalance"],
                "available_to_withdraw": c["availableToWithdraw"],
                "usd_value": c.get("usdValue"),
            }
            for c in acct.get("coin", [])
            if float(c.get("walletBalance", 0)) > 0
        ],
    }


def get_order_history(
    category: str = "spot",
    symbol: str = "",
    limit: int = 20,
) -> dict:
    params: dict = {"category": category, "limit": limit}
    if symbol:
        params["symbol"] = symbol
    resp = get("/v5/order/history", params)
    _check(resp)
    return {"category": category, "orders": resp["result"]["list"]}


def get_open_orders(category: str = "spot", symbol: str = "") -> dict:
    params: dict = {"category": category}
    if symbol:
        params["symbol"] = symbol
    resp = get("/v5/order/realtime", params)
    _check(resp)
    return {"category": category, "orders": resp["result"]["list"]}


def get_positions(category: str = "linear", symbol: str = "") -> dict:
    params: dict = {"category": category}
    if symbol:
        params["symbol"] = symbol
    resp = get("/v5/position/list", params)
    _check(resp)
    positions = [p for p in resp["result"]["list"] if float(p.get("size", 0)) != 0]
    return {"category": category, "positions": positions}


def create_internal_transfer(
    transfer_id: str,
    coin: str,
    amount: str,
    from_account: str,
    to_account: str,
) -> dict:
    resp = post("/v5/asset/transfer/inter-transfer", {
        "transferId": transfer_id,
        "coin": coin,
        "amount": amount,
        "fromAccountType": from_account,
        "toAccountType": to_account,
    })
    _check(resp)
    return resp["result"]


def _check(resp: dict) -> None:
    if resp.get("retCode") != 0:
        raise RuntimeError(f"Bybit API error {resp['retCode']}: {resp.get('retMsg')}")
