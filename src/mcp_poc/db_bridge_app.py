import json
import subprocess

import streamlit as st

MCP_COMMAND = [".venv/bin/python", "src/mcp_poc/db_bridge.py"]


def call_mcp_tool(tool_name, args=None):
    """Send a JSON-RPC request to the MCP server over stdio."""
    process = subprocess.Popen(
        MCP_COMMAND,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    # Build JSON-RPC request
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "call_tool",
        "params": {"name": tool_name, "arguments": args or {}},
    }

    # Send request and read response
    stdout, stderr = process.communicate(json.dumps(request) + "\n", timeout=10)

    if stderr:
        st.error(stderr)

    try:
        # Parse JSON response (first valid JSON line)
        for line in stdout.splitlines():
            if line.strip().startswith("{"):
                return json.loads(line)
        return {"error": "No JSON response from MCP server"}
    except json.JSONDecodeError:
        return {"error": "Invalid JSON from MCP server", "raw": stdout}


# -----------------------------
# Streamlit UI
# -----------------------------
st.title("🔗 MCP PostgreSQL Client Bridge")

tool = st.selectbox("Select Tool", ["test_connection", "list_tables", "query"])

if tool == "query":
    sql = st.text_area("SQL Query", "SELECT * FROM auth.users")
    limit = st.number_input("Limit", 1, 1000, 10)
    if st.button("Run Query"):
        result = call_mcp_tool("query", {"sql": sql, "limit": limit})
        st.json(result)

elif tool == "list_tables":
    if st.button("List Tables"):
        result = call_mcp_tool("list_tables")
        st.json(result)

elif tool == "test_connection":
    if st.button("Test Connection"):
        result = call_mcp_tool("test_connection")
        st.write(result)
