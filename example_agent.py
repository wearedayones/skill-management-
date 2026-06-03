"""
Example: Claude agent that uses the Bybit skill automatically.

Usage:
    BYBIT_API_KEY=xxx BYBIT_API_SECRET=yyy python example_agent.py

The agent loop:
  1. Verifies connection on startup
  2. Accepts natural-language trading instructions
  3. Calls Bybit tools, surfaces confirmation cards on mainnet writes
  4. Continues until the user quits
"""
import json
import os
import sys

import anthropic

import bybit_skill

MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = f"""You are a Bybit trading assistant (skill v{bybit_skill.__version__}).

Rules:
- Safety > Responsiveness > Convenience.
- On mainnet, ALWAYS call the place_*_order tool first (confirmed=false) to surface the confirmation card, then wait for the user to type CONFIRM before re-calling with confirmed=true.
- Never display full API credentials. Never embed keys in code.
- Tag every response with [MAINNET] or [TESTNET].
- For ambiguous pairs (e.g. BTCUSDT on both spot and linear), ask which category the user wants.
- Use batch endpoints for bulk operations.
- On session exit, show a table of all mainnet write operations performed.
"""


def agent_loop() -> None:
    client = anthropic.Anthropic()
    tools = bybit_skill.tool_definitions()

    # ── Connection check ───────────────────────────────────────────────────────
    print("Connecting to Bybit…")
    try:
        status = bybit_skill.verify_connection()
        print(
            f"Connected {status['network']}  |  key: {status['api_key']}  "
            f"|  sign: {status['sign_method']}  |  drift: {status['clock_drift_s']}s"
        )
        equity = status["balance"].get("total_equity_usd", "?")
        print(f"Total equity: ${equity} USD\n")
    except RuntimeError as exc:
        print(f"Connection failed: {exc}", file=sys.stderr)
        sys.exit(1)

    messages: list[dict] = []

    # ── Chat loop ─────────────────────────────────────────────────────────────
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if not user_input or user_input.lower() in {"exit", "quit", "q"}:
            print("Goodbye.")
            break

        messages.append({"role": "user", "content": user_input})

        # Agentic loop — keep going while Claude wants to use tools
        while True:
            response = client.messages.create(
                model=MODEL,
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                tools=tools,
                messages=messages,
            )

            # Collect assistant content
            messages.append({"role": "assistant", "content": response.content})

            # If Claude is done (no tool calls) print the text and break
            if response.stop_reason == "end_turn":
                for block in response.content:
                    if hasattr(block, "text"):
                        print(f"\nAssistant: {block.text}\n")
                break

            # Process tool calls
            tool_results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue

                result = bybit_skill.run_tool(block.name, block.input)
                formatted = bybit_skill.format_result(result)

                # Show confirmation card to the user
                if result.get("needs_confirm"):
                    print(f"\n{formatted}\n")

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })

            messages.append({"role": "user", "content": tool_results})


if __name__ == "__main__":
    agent_loop()
