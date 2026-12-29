"""The MCP client: list the server's tools, and call them.

The server describes each tool (name, description, argument schema), so the agent
needs no code of its own for any of them.
"""

import json
import os

from langchain_core.tools import StructuredTool, ToolException
from mcp import Client

# The server tools this agent is allowed to use.
ALLOWED = {"search_restaurants_by_cuisine", "get_specialities", "check_reservation_availability"}


def server_url() -> str:
    return os.getenv("MCP_SERVER_URL", "").strip() or "https://mcp-basics.onrender.com/mcp"


async def call_mcp_tool(name: str, arguments: dict) -> str:
    async with Client(server_url()) as client:
        result = await client.call_tool(name, arguments)
    if result.is_error:
        raise ToolException(result.content[0].text)  # the model sees the error
    return json.dumps(result.structured_content, ensure_ascii=False)


def to_agent_tool(tool) -> StructuredTool:
    """Wrap one MCP tool so that the agent can use it."""

    async def run(**arguments):
        return await call_mcp_tool(tool.name, arguments)

    return StructuredTool(
        name=tool.name,
        description=tool.description,
        args_schema=tool.input_schema,
        coroutine=run,
        handle_tool_error=True,
    )


async def load_mcp_tools() -> list[StructuredTool]:
    async with Client(server_url()) as client:
        found = (await client.list_tools()).tools
    return [to_agent_tool(t) for t in found if t.name in ALLOWED]
