from mcp.server.fastmcp import FastMCP
from tools.timebutler import get_users

mcp = FastMCP("timebutler")

@mcp.tool()
def get_all_users():
    return get_users()


if __name__ == "__main__":
    mcp.run(transport="stdio")