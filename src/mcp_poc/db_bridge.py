from fastmcp import FastMCP
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from common._konstants import *

# Initialize MCP app
mcp = FastMCP(name="Postgres MCP Server")

engine = create_engine(get_connection_string(), echo=False, future=True)


# --- MCP Tools ---


@mcp.tool
def test_connection() -> str:
    """Test the PostgreSQL connection."""
    try:
        with engine.connect() as conn:
            version = conn.execute(text("SELECT version();")).scalar()
        return f"Connected to PostgreSQL: {version}"
    except Exception as e:
        return f"Connection failed: {e}"


@mcp.tool
def query(sql: str, limit: int = 10):
    """
    Execute a SQL query and return up to N rows.
    Example: {"sql": "SELECT * FROM users", "limit": 5}
    """
    try:
        with engine.connect() as conn:
            result = conn.execute(text(f"{sql} LIMIT {limit}"))
            rows = [dict(row._mapping) for row in result]
        return rows
    except SQLAlchemyError as e:
        return {"error": str(e)}


@mcp.tool
def list_tables():
    """List all tables in the connected database."""
    query = """
    SELECT table_schema, table_name
    FROM information_schema.tables
    WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
    ORDER BY table_schema, table_name;
    """
    try:
        with engine.connect() as conn:
            result = conn.execute(text(query))
            return [dict(row._mapping) for row in result]
    except SQLAlchemyError as e:
        return {"error": str(e)}


# --- Entrypoint ---
if __name__ == "__main__":
    mcp.run()
