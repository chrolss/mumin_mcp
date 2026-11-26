#!/usr/bin/env python3
"""
Test client for the mumin-mcp FastMCP server.

Usage:
    python test_mumin_mcp.py                          # default URL
    python test_mumin_mcp.py http://192.168.1.50:8000/mcp
    python test_mumin_mcp.py --skip-update            # skip the mutating tool
"""

import argparse
import asyncio
import json
import sys
from typing import Any

from fastmcp import Client


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def pretty(obj: Any) -> str:
    """Pretty-print anything that might come back from a tool."""
    try:
        return json.dumps(obj, indent=2, default=str, ensure_ascii=False)
    except Exception:
        return repr(obj)


async def call_and_report(client: Client, name: str, arguments: dict | None = None) -> Any:
    """Call a tool, print a clear pass/fail report, and return the result data."""
    print(f"\n{'─'*60}")
    print(f"▶  {name}({arguments or {}})")
    print(f"{'─'*60}")
    try:
        result = await client.call_tool(name, arguments or {})
        # FastMCP Client returns a CallToolResult; .data is the deserialized payload
        data = result.data if hasattr(result, "data") else result
        print("✅  SUCCESS")
        print(pretty(data))
        return data
    except Exception as exc:
        print(f"❌  FAILED: {type(exc).__name__}: {exc}")
        return None


# ---------------------------------------------------------------------------
# Test suite
# ---------------------------------------------------------------------------

async def run_tests(server_url: str, skip_update: bool = False) -> None:
    print(f"Connecting to MCP server at: {server_url}")
    print("=" * 60)

    async with Client(server_url) as client:
        # 1. Discovery
        print("\n📋  Listing available tools …")
        tools = await client.list_tools()
        tool_names = [t.name for t in tools]
        print(f"Found {len(tools)} tool(s): {tool_names}")

        expected = {
            "db_health_check",
            "create_db_session",
            "get_finance_categories",
            "get_finance_posts",
            "update_finance_post",
        }
        missing = expected - set(tool_names)
        if missing:
            print(f"⚠️  Missing expected tools: {missing}")
        else:
            print("✅  All expected tools are present")

        # 2. db_health_check
        await call_and_report(client, "db_health_check")

        # 3. create_db_session  (default + explicit name)
        await call_and_report(client, "create_db_session")
        await call_and_report(client, "create_db_session", {"db_name": "analytics"})
        await call_and_report(client, "create_db_session", {"db_name": "lovable"})

        # 4. get_finance_categories
        cats = await call_and_report(client, "get_finance_categories")

        # 5. get_finance_posts – several filter combinations
        await call_and_report(client, "get_finance_posts")  # no filters
        await call_and_report(
            client,
            "get_finance_posts",
            {"year_month": ["2024-01", "2024-02"]},
        )
        await call_and_report(
            client,
            "get_finance_posts",
            {
                "parent_category": ["Food", "Housing"],  # adjust to real values if needed
                "payment_method": ["card"],
            },
        )
        # If we got real categories earlier, use one of them
        if isinstance(cats, list) and cats and isinstance(cats[0], dict):
            sample_cat = cats[0].get("category")
            sample_parent = cats[0].get("parent_category")
            if sample_cat:
                await call_and_report(
                    client,
                    "get_finance_posts",
                    {"category": [sample_cat]},
                )
            if sample_parent:
                await call_and_report(
                    client,
                    "get_finance_posts",
                    {"parent_category": [sample_parent]},
                )

        # 6. update_finance_post (mutating – optional)
        if skip_update:
            print("\n⏭️  Skipping update_finance_post (--skip-update)")
        else:
            print(
                "\n⚠️  update_finance_post will CHANGE data in the database.\n"
                "    Using a safe test value. Pass --skip-update to avoid this."
            )
            # Pick a realistic year_month / category from earlier results if possible
            year_month = "2024-01"
            category = "Groceries"  # change to a real category that exists
            if isinstance(cats, list) and cats and isinstance(cats[0], dict):
                category = cats[0].get("category") or category

            await call_and_report(
                client,
                "update_finance_post",
                {
                    "year_month": year_month,
                    "category": category,
                    "amount": 1234,  # deliberate test value
                },
            )

        print("\n" + "=" * 60)
        print("All tests finished.")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Test the mumin-mcp FastMCP server")
    parser.add_argument(
        "url",
        nargs="?",
        default="http://192.168.2.115:8765/mcp",
        help="MCP server URL (default: http://127.0.0.1:8000/mcp)",
    )
    parser.add_argument(
        "--skip-update",
        action="store_true",
        help="Do not call the mutating update_finance_post tool",
    )
    args = parser.parse_args()

    try:
        asyncio.run(run_tests(args.url, skip_update=args.skip_update))
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(1)
    except Exception as exc:
        print(f"\nFatal error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
