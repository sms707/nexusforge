"""MCP (Model Context Protocol) server for AI agent integration.

Allows AI agents (Claude, Cursor, etc.) to query NexusForge manifests
directly through the MCP protocol.
"""

from __future__ import annotations

import json
from typing import Any

from app.models.query import QueryRequest
from app.services.query import QueryEngine

# Global query engine instance (shared with API)
_query_engine: QueryEngine | None = None


def init_mcp(engine: QueryEngine) -> None:
    """Initialize the MCP server with a query engine instance."""
    global _query_engine
    _query_engine = engine


# MCP Tool definitions
MCP_TOOLS = [
    {
        "name": "nexusforge_query",
        "description": "Query the NexusForge knowledge engine. "
        "Returns structured answers with confidence scores and source citations.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The question to ask the knowledge engine.",
                },
                "manifest_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional: restrict to specific manifest IDs.",
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum results to return (1-50).",
                    "default": 10,
                },
                "confidence_threshold": {
                    "type": "number",
                    "description": "Minimum confidence score (0.0-1.0).",
                    "default": 0.5,
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "nexusforge_list_manifests",
        "description": "List all compiled knowledge manifests available for querying.",
        "input_schema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "nexusforge_health",
        "description": "Check if NexusForge is running and healthy.",
        "input_schema": {
            "type": "object",
            "properties": {},
        },
    },
]


async def handle_mcp_call(tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Handle an MCP tool call."""
    if _query_engine is None:
        return {"error": "NexusForge not initialized"}

    if tool_name == "nexusforge_query":
        request = QueryRequest(
            query=arguments["query"],
            manifest_ids=arguments.get("manifest_ids"),
            max_results=arguments.get("max_results", 10),
            confidence_threshold=arguments.get("confidence_threshold", 0.5),
        )
        response = await _query_engine.query(request)
        return response.model_dump()

    elif tool_name == "nexusforge_list_manifests":
        # Access manifests from the query engine
        manifests = _query_engine._manifests if hasattr(_query_engine, "_manifests") else {}
        return {
            "manifests": [
                {
                    "id": mid,
                    "name": m.name,
                    "version": m.version,
                    "entity_count": len(m.graph.entities),
                    "relationship_count": len(m.graph.relationships),
                }
                for mid, m in manifests.items()
            ]
        }

    elif tool_name == "nexusforge_health":
        return {
            "status": "ok",
            "service": "NexusForge",
            "version": "0.1.0",
            "manifest_count": len(_query_engine._manifests) if hasattr(_query_engine, "_manifests") else 0,
        }

    return {"error": f"Unknown tool: {tool_name}"}


# FastAPI endpoint to serve MCP
from fastapi import APIRouter

mcp_router = APIRouter(prefix="/mcp", tags=["mcp"])


@mcp_router.get("/tools")
async def list_tools() -> list[dict[str, Any]]:
    """List available MCP tools."""
    return MCP_TOOLS


@mcp_router.post("/call")
async def call_tool(body: dict[str, Any]) -> dict[str, Any]:
    """Call an MCP tool."""
    tool_name = body.get("name", "")
    arguments = body.get("arguments", {})
    return await handle_mcp_call(tool_name, arguments)
