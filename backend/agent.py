"""The restaurant agent: an LLM that decides which tools to call.

Tools come from two places:
  * a local tool in tools.py
  * tools published by an MCP server (mcp_tools.py)
"""

import os

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

from mcp_tools import load_mcp_tools
from tools import get_restaurant_details

SYSTEM_PROMPT = """You are a friendly restaurant assistant. You help people find restaurants, \
learn about their dishes and check table availability.

- Use the tools for every fact about restaurants. Never invent one.
- Cuisines: Indian, Italian, Chinese, Mexican.
- Availability data exists only for 2024-11-15, 2024-11-16 and 2024-11-17.
- To check availability you need the restaurant, date and party size. Ask for whatever is missing.
- You can check availability but you cannot make a booking.
- If a tool fails or is missing, say so plainly.
- Keep replies short."""


def _model():
    return init_chat_model(os.getenv("MODEL", "google_genai:gemini-3.5-flash-lite"))


def _tool_calls(messages: list) -> list[dict]:
    """The tools the model chose, with what each one returned."""
    outputs = {m.tool_call_id: m.text for m in messages if m.type == "tool"}
    return [
        {"name": call["name"], "args": call["args"], "output": outputs.get(call["id"], "")}
        for m in messages
        if m.type == "ai"
        for call in m.tool_calls
    ]


async def run_agent(message: str, history: list[dict], model=None) -> dict:
    """Answer one user message. Returns {"reply": str, "tool_calls": [...]}."""
    tools = [get_restaurant_details, *await load_mcp_tools()]
    agent = create_agent(model or _model(), tools, system_prompt=SYSTEM_PROMPT)

    messages = [*history, {"role": "user", "content": message}]
    # The agent loops: model -> tool -> model ... until the model replies without a tool call.
    result = await agent.ainvoke({"messages": messages}, {"recursion_limit": 12})

    new = result["messages"][len(messages):]
    return {"reply": new[-1].text, "tool_calls": _tool_calls(new)}
