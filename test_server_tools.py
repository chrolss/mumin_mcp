#!/usr/bin/env python3
"""Test MCP server tools via StreamableHttpTransport."""

import asyncio
import sys

import mcp
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport


SERVER_URL = "http://192.168.2.115:8765/mcp"


async def list_tools(session: Client) -> None:
    print(f"\n{'='*60}")
    print(f"  Listing tools...")
    print(f"{'='*60}")
    result = await session.list_tools()
    tools = result.tools
    print(f"  Found {tools} tools:\n")
    for tool in tools:
        print(f"  - {tool.name}: {tool.description}")


async def test_db_health_check(session: Client) -> None:
    print(f"\n{'='*60}")
    print(f"  Testing: db_health_check")
    print(f"{'='*60}")
    result = await session.call_tool("db_health_check", arguments={})
    print(f"  Result: {result.content}")


async def test_create_db_session(session: Client) -> None:
    print(f"\n{'='*60}")
    print(f"  Testing: create_db_session")
    print(f"{'='*60}")
    result = await session.call_tool("create_db_session", arguments={})
    print(f"  Result: {result.content}")

async def test_get_finance_posts(session: Client) -> None:
    print(f"\n{'='*60}")
    print(f"  Testing: get_finance_posts")
    print(f"{'='*60}")
    result = await session.call_tool("get_finance_posts", arguments={"year_month": ["2026-09"], "category": ["C lön"]}) 
    print(f"  Result: {result.content}")  

async def test_update_finance_post(session: Client) -> None:
    print(f"\n{'='*60}")
    print(f"  Testing: update_finance_post")
    print(f"{'='*60}")
    result = await session.call_tool("update_finance_post", arguments={"year_month": '2026-09', "category": "C lön", "amount": 666})
    print(f" Result: {result.content}")

async def test_execute_sql(session: Client) -> None:
    print(f"\n{'='*60}")
    print(f"  Testing: execute_sql")
    print(f"{'='*60}")

    # Test without params
    result = await session.call_tool("execute_sql", arguments={"sql": "SELECT 1 AS test"})
    print(f"  Test 1 (SELECT 1): {result.content}")

    # Test with params
    result = await session.call_tool("execute_sql", arguments={"sql": "SELECT 42 AS answer", "params": []})
    print(f"  Test 2 (with params=[]): {result.content}")

    # Test error handling
    result = await session.call_tool("execute_sql", arguments={"sql": "SELECT nonexistent_table"})
    print(f"  Test 3 (bad query): {result.content}")


async def main() -> None:
    print(f"Connecting to MCP server at {SERVER_URL}...")

    transport = StreamableHttpTransport(url=SERVER_URL)

    async with transport.connect_session() as session:
        # Initialize
        await session.initialize()
        print(f"  Session initialized. ")

        # List tools
        await list_tools(session)

        # Update lovable post
        await test_update_finance_post(session)

        # Test each tool
        await test_db_health_check(session)
        await test_create_db_session(session)
        await test_execute_sql(session)
        await test_get_finance_posts(session)

    print(f"\n✅ All tests completed!")


if __name__ == "__main__":
    asyncio.run(main())
