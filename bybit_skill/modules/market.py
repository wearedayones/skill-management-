"""Market data module — prices, orderbook, klines, funding rates."""
from ..client import get


def get_price(symbol: str, category: str = "spot") -> dict:
    resp = get("/v5/market/tickers", {"category": category, "symbol": symbol})
    _check(resp)
    items = resp["result"]["list"]
    if not items:
        raise ValueError(f"Symbol {symbol!r} not found in category {category!r}")
    t = items[0]
    return {
        "symbol": t["symbol"],
        "last_price": t["lastPrice"],
        "bid": t.get("bid1Price"),
        "ask": t.get("ask1Price"),
        "volume_24h": t.get("volume24h"),
        "price_change_24h_pct": t.get("price24hPcnt"),
        "category": category,
    }


def get_orderbook(symbol: str, category: str = "spot", limit: int = 25) -> dict:
    resp = get("/v5/market/orderbook", {"category": category, "symbol": symbol, "limit": limit})
    _check(resp)
    r = resp["result"]
    return {"symbol": r["s"], "bids": r["b"], "asks": r["a"], "ts": r["ts"]}


def get_klines(symbol: str, interval: str, category: str = "spot", limit: int = 200) -> dict:
    resp = get("/v5/market/kline", {
        "category": category, "symbol": symbol, "interval": interval, "limit": limit,
    })
    _check(resp)
    return {
        "symbol": resp["result"]["symbol"],
        "interval": interval,
        "klines": resp["result"]["list"],
    }


def get_funding_rate(symbol: str) -> dict:
    resp = get("/v5/market/funding/history", {"category": "linear", "symbol": symbol, "limit": 1})
    _check(resp)
    items = resp["result"]["list"]
    if not items:
        raise ValueError(f"No funding rate data for {symbol!r}")
    item = items[0]
    return {
        "symbol": item["symbol"],
        "funding_rate": item["fundingRate"],
        "funding_rate_timestamp": item["fundingRateTimestamp"],
    }


def get_instruments(category: str = "spot", symbol: str = "") -> dict:
    params: dict = {"category": category}
    if symbol:
        params["symbol"] = symbol
    resp = get("/v5/market/instruments-info", params)
    _check(resp)
    return resp["result"]


def _check(resp: dict) -> None:
    if resp.get("retCode") != 0:
        raise RuntimeError(f"Bybit API error {resp['retCode']}: {resp.get('retMsg')}")
