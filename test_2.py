#!/usr/bin/env python3
"""Test MCP server tools via StreamableHttpTransport."""

import asyncio
import sys

import mcp
from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamable_http_client


SERVER_URL = "http://192.168.2.115:8765/mcp"


async def list_tools(session: ClientSession) -> None:
    print(f"\n{'='*60}")
    print(f"  Listing tools...")
    print(f"{'='*60}")
    try:
        async def _list_tools():
            async with streamable_http_client(SERVER_URL) as (
                    read_stream,
                    write_stream,
                    _get_session_id,
                    ):
                    session = await ClientSession(read_stream, write_stream).__aenter__()
                    result = await session.call_tool("db_health_check", {})
                    return result
        result = asyncio.run(_list_tools)
        print(f"  Found {tools} tools:\n")
    except Exception as e:
        print(f"Error {e}")

async def main() -> None:
    print(f"Connecting to MCP server at {SERVER_URL}...")


    # List tools
    await list_tools(session)

        # Update lovable post
        #await test_update_finance_post(session)

        # Test each tool
        #await test_db_health_check(session)
        #await test_create_db_session(session)
        #await test_execute_sql(session)
        #await test_get_finance_posts(session)

    print(f"\n✅ All tests completed!")


if __name__ == "__main__":
    asyncio.run(main())
