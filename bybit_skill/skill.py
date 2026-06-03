"""
Bybit AI Agent Skill — top-level orchestrator.

On first use call `verify_connection()` to confirm clock sync, auth,
and display available balance. Then drive tool calls via `run_tool()`.
"""
import json
import os
from typing import Any

from .auth import mask_key
from .client import get, env_tag, base_url
from .confirmation import ConfirmationRequired
from .tools import dispatch, TOOL_DEFINITIONS


__version__ = "1.4.1"


def verify_connection() -> dict:
    """
    Run the three-step connection check defined in SKILL.md:
    1. Server clock diff  2. Signature test  3. Balance display
    Returns a status dict; raises RuntimeError on hard failure.
    """
    import time

    # Step 1 — clock sync
    time_resp = get("/v5/market/time")
    if time_resp.get("retCode") != 0:
        raise RuntimeError("Cannot reach Bybit API.")
    server_ms = int(time_resp["result"]["timeSecond"]) * 1000
    local_ms = int(time.time() * 1000)
    drift_s = abs(server_ms - local_ms) / 1000
    if drift_s > 5:
        raise RuntimeError(f"Clock drift {drift_s:.1f}s exceeds 5s. Sync your system clock.")

    # Step 2 — auth test (also step 3)
    from .modules.account import get_wallet_balance
    balance = get_wallet_balance()

    # Determine signing method
    rsa_path = os.getenv("BYBIT_API_PRIVATE_KEY_PATH", "")
    sign_method = "RSA-SHA256" if rsa_path else "HMAC-SHA256"
    api_key = os.getenv("BYBIT_API_KEY", "")

    return {
        "status": "connected",
        "network": env_tag(),
        "api_key": mask_key(api_key),
        "sign_method": sign_method,
        "clock_drift_s": round(drift_s, 3),
        "balance": balance,
        "skill_version": __version__,
    }


def run_tool(tool_name: str, tool_input: dict) -> dict:
    """
    Execute a single tool call and return a normalised result dict:
      {"ok": True, "data": ..., "network": "[MAINNET]"}   on success
      {"ok": False, "error": "...", "needs_confirm": True, "card": "..."}  when confirmation is needed
      {"ok": False, "error": "..."}   on other errors
    """
    tag = env_tag()
    try:
        data = dispatch(tool_name, tool_input)
        return {"ok": True, "data": data, "network": tag}
    except ConfirmationRequired as exc:
        return {
            "ok": False,
            "needs_confirm": True,
            "card": exc.card,
            "network": tag,
            "error": "Confirmation required before executing this trade.",
        }
    except RuntimeError as exc:
        return {"ok": False, "error": str(exc), "network": tag}
    except ValueError as exc:
        return {"ok": False, "error": str(exc), "network": tag}


def tool_definitions() -> list[dict]:
    """Return the Anthropic-format tool list for use in messages.create()."""
    return TOOL_DEFINITIONS


def format_result(result: dict) -> str:
    """Pretty-print a run_tool result for display in a chat interface."""
    if result.get("needs_confirm"):
        return result["card"]
    if not result["ok"]:
        return f"Error {result.get('network', '')}: {result['error']}"
    return f"{result.get('network', '')} {json.dumps(result['data'], indent=2)}"
