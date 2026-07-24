#!/usr/bin/env python3
"""CLI entrypoint for Mumin MCP server."""

import argparse
import sys

from src.mumin_mcp.config import settings

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765,
                        help="Port to bind to (default: 8765)")
    parser.add_argument("--host", type=str, default="localhost")
    args = parser.parse_args()

    # Variables from .env are read correctly
    print(f"🚀 Starting Mumin MCP Server...")
    print(f"   Database: {settings.db_url}")
    print(f"   Debug: {settings.debug}")
    print(f"   Port: {args.port}")

    from src.mumin_mcp.server import mcp

    mcp.run(transport="streamable-http",
            stateless_http=True,
            host=args.host,
            port=args.port)
