import os
import requests
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "Open-vidIQ",
    host="0.0.0.0",
    port=int(os.getenv("PORT", "8000")),
    stateless_http=True,
    json_response=True,
)

@mcp.tool()
def server_status() -> dict:
    """Check MCP server readiness."""
    return {
        "server": "Open-vidIQ",
        "status": "online",
        "mode": "read-only",
        "api_configured": bool(
            os.getenv("YOUTUBE_API_KEY")
        ),
    }

@mcp.tool()
def channel_stats(handle: str = "@oopsiepip") -> dict:
    """Get public YouTube channel statistics."""
    key = os.getenv("YOUTUBE_API_KEY")

    if not key:
        return {"error": "YouTube API key not configured"}

    response = requests.get(
        "https://www.googleapis.com/youtube/v3/channels",
        params={
            "part": "snippet,statistics",
            "forHandle": handle.lstrip("@"),
            "key": key,
        },
        timeout=20,
    )

    if response.status_code != 200:
        return {"error": f"YouTube API HTTP {response.status_code}"}

    items = response.json().get("items", [])

    if not items:
        return {"error": "Channel not found"}

    channel = items[0]

    return {
        "channel": channel["snippet"]["title"],
        "channel_id": channel["id"],
        "statistics": channel["statistics"],
    }

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
