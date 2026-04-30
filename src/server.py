"""MCP server exposing trademark-watch tools to Claude/Cursor/Windsurf.

Tools:
  - tm_search(query, limit)           — search USPTO for a mark
  - tm_watch_add(mark, classes, ...)  — start watching a mark
  - tm_watch_list()                   — show current watches
  - tm_watch_scan()                   — run the daily-style scan, return new alerts
  - tm_alerts(since)                  — show recent alerts

Run as:
    python -m src.server
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from . import storage
from .match import class_overlap, score
from .uspto import USPTOClient

server = Server("mcp-trademark")


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="tm_search",
            description="Search the USPTO trademark database for a word mark. Returns up to `limit` matches with serial number, owner, status, and filing date.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The mark text to search for"},
                    "limit": {"type": "integer", "default": 25, "minimum": 1, "maximum": 100},
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="tm_watch_add",
            description="Start watching a trademark. Daily scans will alert when similar new filings appear.",
            inputSchema={
                "type": "object",
                "properties": {
                    "mark": {"type": "string"},
                    "classes": {"type": "array", "items": {"type": "string"}, "description": "International classes to filter by, e.g. ['009','042']. Empty = all classes."},
                    "threshold": {"type": "number", "default": 0.75, "minimum": 0.0, "maximum": 1.0},
                    "notify_email": {"type": "string"},
                },
                "required": ["mark"],
            },
        ),
        Tool(
            name="tm_watch_list",
            description="List all currently-watched marks.",
            inputSchema={"type": "object", "properties": {}},
        ),
        Tool(
            name="tm_watch_scan",
            description="Run an on-demand scan: for each watched mark, search the USPTO for similar new filings and record any above threshold as alerts.",
            inputSchema={"type": "object", "properties": {}},
        ),
        Tool(
            name="tm_alerts",
            description="List recent alerts (similar marks that crossed threshold).",
            inputSchema={
                "type": "object",
                "properties": {
                    "since": {"type": "string", "description": "ISO date YYYY-MM-DD"},
                    "watch_id": {"type": "integer"},
                },
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    if name == "tm_search":
        return await _tm_search(**arguments)
    if name == "tm_watch_add":
        return await _tm_watch_add(**arguments)
    if name == "tm_watch_list":
        return await _tm_watch_list()
    if name == "tm_watch_scan":
        return await _tm_watch_scan()
    if name == "tm_alerts":
        return await _tm_alerts(**arguments)
    return [TextContent(type="text", text=f"unknown tool: {name}")]


async def _tm_search(query: str, limit: int = 25) -> list[TextContent]:
    client = USPTOClient()
    try:
        hits = await asyncio.to_thread(client.search, query, limit=limit)
    finally:
        client.close()
    payload = [
        {
            "serial_number": h.serial_number,
            "mark": h.mark,
            "owner": h.owner,
            "status": h.status,
            "filing_date": h.filing_date,
            "classes": h.classes,
        }
        for h in hits
    ]
    return [TextContent(type="text", text=json.dumps({"count": len(payload), "results": payload}, indent=2))]


async def _tm_watch_add(mark: str, classes: list[str] | None = None, threshold: float = 0.75, notify_email: str | None = None) -> list[TextContent]:
    wid = await asyncio.to_thread(storage.add_watch, mark, classes=classes, threshold=threshold, notify_email=notify_email)
    return [TextContent(type="text", text=json.dumps({"watch_id": wid, "mark": mark, "classes": classes, "threshold": threshold}))]


async def _tm_watch_list() -> list[TextContent]:
    rows = await asyncio.to_thread(storage.list_watches)
    return [TextContent(type="text", text=json.dumps(rows, indent=2))]


async def _tm_watch_scan() -> list[TextContent]:
    watches = await asyncio.to_thread(storage.list_watches)
    client = USPTOClient()
    new_alerts = []
    try:
        for w in watches:
            hits = await asyncio.to_thread(client.search, w["mark"], limit=50)
            classes = w["classes"].split(",") if w.get("classes") else None
            for h in hits:
                if not class_overlap(classes, h.classes):
                    continue
                m = score(w["mark"], h.mark)
                if m.score >= float(w["threshold"]):
                    is_new = await asyncio.to_thread(
                        storage.record_alert, w["id"], h.serial_number, h.mark, m.score, m.notes
                    )
                    if is_new:
                        new_alerts.append({
                            "watch": w["mark"],
                            "candidate": h.mark,
                            "serial": h.serial_number,
                            "score": round(m.score, 3),
                            "notes": m.notes,
                        })
    finally:
        client.close()
    return [TextContent(type="text", text=json.dumps({"new_alerts": len(new_alerts), "alerts": new_alerts}, indent=2))]


async def _tm_alerts(since: str | None = None, watch_id: int | None = None) -> list[TextContent]:
    rows = await asyncio.to_thread(storage.list_alerts, watch_id=watch_id, since=since)
    return [TextContent(type="text", text=json.dumps(rows, indent=2))]


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="mcp-trademark",
                server_version="0.1.0",
                capabilities=server.get_capabilities(notification_options=None, experimental_capabilities={}),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())
