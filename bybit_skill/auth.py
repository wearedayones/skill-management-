"""HMAC-SHA256 and RSA-SHA256 authentication for Bybit V5 API."""
import hashlib
import hmac
import os
import subprocess
import base64
import time
from pathlib import Path


def get_timestamp() -> str:
    return str(int(time.time() * 1000))


def _param_str(timestamp: str, api_key: str, recv_window: str, payload: str) -> str:
    return f"{timestamp}{api_key}{recv_window}{payload}"


def _sign_hmac(param_str: str, secret: str) -> str:
    return hmac.new(secret.encode(), param_str.encode(), hashlib.sha256).hexdigest()


def _sign_rsa(param_str: str, key_path: str) -> str:
    result = subprocess.run(
        ["openssl", "dgst", "-sha256", "-sign", key_path],
        input=param_str.encode(),
        capture_output=True,
        check=True,
    )
    return base64.b64encode(result.stdout).decode()


def build_headers(api_key: str, payload: str, recv_window: str = "5000") -> dict:
    """Return signed Bybit request headers. RSA takes priority over HMAC when both are set."""
    timestamp = get_timestamp()
    ps = _param_str(timestamp, api_key, recv_window, payload)

    rsa_path = os.getenv("BYBIT_API_PRIVATE_KEY_PATH", "")
    secret = os.getenv("BYBIT_API_SECRET", "")

    if rsa_path:
        path = Path(rsa_path)
        if not path.exists() or not path.is_file():
            raise RuntimeError(f"RSA private key not found: {rsa_path}")
        try:
            subprocess.run(["openssl", "version"], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError("openssl CLI is required for RSA signing but was not found.")
        signature = _sign_rsa(ps, rsa_path)
        extra = {"X-BAPI-SIGN-TYPE": "2"}
    elif secret:
        signature = _sign_hmac(ps, secret)
        extra = {}
    else:
        raise RuntimeError(
            "No credentials found. Set BYBIT_API_KEY + BYBIT_API_SECRET, "
            "or BYBIT_API_KEY + BYBIT_API_PRIVATE_KEY_PATH."
        )

    return {
        "X-BAPI-API-KEY": api_key,
        "X-BAPI-TIMESTAMP": timestamp,
        "X-BAPI-SIGN": signature,
        "X-BAPI-RECV-WINDOW": recv_window,
        "Content-Type": "application/json",
        "User-Agent": "bybit-skill/1.4.1",
        "X-Referer": "bybit-skill",
        **extra,
    }


def mask_key(key: str) -> str:
    """Return a masked version of an API key (first 5 + last 4 chars)."""
    if len(key) < 10:
        return "***"
    return f"{key[:5]}...{key[-4:]}"
