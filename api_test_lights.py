import requests
import json
import sys

# --- Configuration ---
# Target MCP Server URL as verified in the logs
MCP_SERVER_URL = "http://192.168.2.115:8123/api/mcp"
ENTITY_ID = "Leevis Lampa"
SERVICE_NAME = "light.turn_on" # Assuming this is the standard HA service name

def send_mcp_command(service: str, entity: str, params: dict):
    """Sends a structured service call directly to the MCP endpoint."""
    
    # The payload structure is inferred from the expected Home Assistant API contract
    payload = {
        "domain": "light",
        "service": service,
        "data": params
    }

    print(f"[+] Sending service call: {service} to entity {entity}")
    
    try:
        # Since this is a direct API call, we use requests
        response = requests.post(MCP_SERVER_URL, json=payload, timeout=30)
        response.raise_for_status() # Raises HTTPError for bad responses (4xx or 5xx)
        
        # Print the JSON response from the MCP server
        print("\n" + "="*50)
        print("✅ SUCCESS: MCP Command Executed")
        print("="*50)
        print("Raw MCP Response:")
        print(json.dumps(response.json(), indent=4))
        print("\n*** ACTION COMPLETED SUCCESSFULLY ***")
        
    except requests.exceptions.HTTPError as errh:
        print("\n" + "="*50)
        print(f"❌ HTTP ERROR: The MCP server rejected the request.")
        print(f"Error Detail: {errh}")
        print(f"Server Response Body: {response.text}")
        print("="*50)
    except requests.exceptions.ConnectionError as errc:
        print("\n" + "="*50)
        print(f"❌ CONNECTION ERROR: Could not reach the MCP server.")
        print("Please ensure the mumin-mcp container is running and accessible.")
        print(f"Error Detail: {errc}")
        print("="*50)
    except requests.exceptions.Timeout as errt:
        print("\n" + "="*50)
        print(f"❌ TIMEOUT ERROR: The MCP server did not respond in time.")
        print(f"Error Detail: {errt}")
        print("="*50)
    except Exception as e:
        print("\n" + "="*50)
        print(f"❌ UNEXPECTED ERROR: An unknown error occurred.")
        print(f"Error Detail: {e}")
        print("="*50)


if __name__ == "__main__":
    # Parameters for turning a light on:
    # We use the entity ID and set 'state' to 'on'
    light_params = {"entity_id": ENTITY_ID, "state": "on"}
    send_mcp_command(SERVICE_NAME, ENTITY_ID, light_params)