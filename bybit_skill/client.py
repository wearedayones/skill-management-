"""Rate-limited HTTP client for the Bybit V5 REST API."""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Optional

from .auth import build_headers

MAINNET = "https://api.bybit.com"
TESTNET = "https://api-testnet.bybit.com"

# Module-level rate-limit state
_last_get: float = 0.0
_last_post: float = 0.0
_consecutive_rl: int = 0


def base_url() -> str:
    return TESTNET if os.getenv("BYBIT_ENV", "mainnet").lower() == "testnet" else MAINNET


def env_tag() -> str:
    return "[TESTNET]" if os.getenv("BYBIT_ENV", "mainnet").lower() == "testnet" else "[MAINNET]"


def _api_key() -> str:
    key = os.getenv("BYBIT_API_KEY", "")
    if not key:
        raise RuntimeError("BYBIT_API_KEY environment variable is not set.")
    return key


def _wait(method: str) -> None:
    global _last_get, _last_post
    now = time.time()
    min_gap = 0.1 if method == "GET" else 0.3
    ref = _last_get if method == "GET" else _last_post
    gap = min_gap - (now - ref)
    if gap > 0:
        time.sleep(gap)
    if method == "GET":
        _last_get = time.time()
    else:
        _last_post = time.time()


def _handle_rl(attempt: int) -> None:
    global _consecutive_rl
    _consecutive_rl += 1
    if _consecutive_rl >= 3:
        time.sleep(10)
        _consecutive_rl = 0
    else:
        time.sleep(0.5 + attempt * 0.5)


def get(path: str, params: Optional[dict] = None) -> dict:
    """Signed GET against the Bybit V5 API."""
    global _consecutive_rl
    key = _api_key()
    query = urllib.parse.urlencode(params or {})
    url = f"{base_url()}{path}?{query}" if query else f"{base_url()}{path}"

    for attempt in range(3):
        _wait("GET")
        req = urllib.request.Request(url, headers=build_headers(key, query))
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read())
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"HTTP {exc.code}: {exc.reason}") from exc

        if data.get("retCode") == 10006:
            _handle_rl(attempt)
            continue

        _consecutive_rl = 0
        return data

    raise RuntimeError("Bybit rate-limit: failed after 3 retries.")


def post(path: str, body: Optional[dict] = None) -> dict:
    """Signed POST against the Bybit V5 API."""
    global _consecutive_rl
    key = _api_key()
    payload = json.dumps(body or {}, separators=(",", ":"))
    url = f"{base_url()}{path}"

    for attempt in range(3):
        _wait("POST")
        req = urllib.request.Request(
            url, data=payload.encode(), headers=build_headers(key, payload), method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read())
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"HTTP {exc.code}: {exc.reason}") from exc

        if data.get("retCode") == 10006:
            _handle_rl(attempt)
            continue

        _consecutive_rl = 0
        return data

    raise RuntimeError("Bybit rate-limit: failed after 3 retries.")
