from fastmcp import FastMCP

mcp = FastMCP(name="My Simple MCP Server")


@mcp.tool
def echo(message: str) -> str:
    """Echo the input back."""
    return f"You said: {message}"


if __name__ == "__main__":
    mcp.run()
