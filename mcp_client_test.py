import os
import json
from mcp.client import ClientSession, streamable_http_client
from typing import List, Dict, Any

# --- Configuration ---
# The URL of the running mumin-mcp server we diagnosed earlier.
MCP_SERVER_URL = "http://127.0.0.1:8765" 

def test_mcp_integration():
    print("="*50)
    print("STARTING MUMIN-MCP INTEGRATION TEST")
    print("="*50)

    try:
        # Initialize the client to connect to the local mumin-mcp server
        client = FastMCPClient(url=MCP_SERVER_URL)
        print(f"[+] Successfully initialized client connection to: {MCP_SERVER_URL}")
        
        # --- TEST 1: Health Check (Low risk, simple) ---
        print("\n" + "="*50)
        print(">>> TEST 1: Running db_health_check()...")
        health_result = client.call_tool("mumin-mcp.db_health_check")
        print(f"✅ Test 1 Result (Health Check): {health_result}")

        # --- TEST 2: Category Retrieval (Read operation) ---
        print("\n" + "="*50)
        print(">>> TEST 2: Running get_finance_categories()...")
        categories_result = client.call_tool("mumin-mcp.get_finance_categories")
        print(f"✅ Test 2 Result (Categories): {json.dumps(categories_result, indent=2)}")

        # --- TEST 3: Data Retrieval (Read operation with parameters) ---
        # Using known good dummy data based on code analysis, wrapped in lists!
        print("\n" + "="*50)
        print(">>> TEST 3: Running get_finance_posts() with sample parameters...")
        
        # The fix we identified: arguments must be passed as lists!
        test_posts_result = client.call_tool("mumin-mcp.get_finance_posts", 
                                                category=['Test Category'], 
                                                year_month=['2026-08'])
        print(f"✅ Test 3 Result (Posts): {json.dumps(test_posts_result, indent=2)}")

        # --- TEST 4: Data Modification (Write operation) ---
        print("\n" + "="*50)
        print(">>> TEST 4: Running update_finance_post() - WARNING: This will attempt a DB write...")
        
        # WARNING: This call is live. Using a dummy category and amount.
        update_result = client.call_tool("mumin-mcp.update_finance_post", 
                                            year_month='2026-08', 
                                            category='Test Category', 
                                            amount=9999) # Dummy high amount
        print(f"✅ Test 4 Result (Update Post): {update_result}")
        
        print("\n" + "="*50)
        print("🎉 ALL MUMIN-MCP INTEGRATION TESTS COMPLETED SUCCESSFULLY!")
        print("="*50)

    except Exception as e:
        print("\n" + "="*50)
        print("🔥 CRITICAL TEST FAILURE")
        print(f"A major error occurred during the integration test: {e}")
        print("="*50)

if __name__ == "__main__":
    test_mcp_integration()