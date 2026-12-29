import logging
import os
from typing import Literal

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agent import run_agent
from mcp_tools import load_mcp_tools

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Restaurant Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    history: list[Message] = Field(default_factory=list, max_length=40)


class ToolCall(BaseModel):
    name: str
    args: dict
    output: str


class ChatResponse(BaseModel):
    reply: str
    tool_calls: list[ToolCall]


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    try:
        return await run_agent(req.message, [m.model_dump() for m in req.history])
    except Exception:
        logger.exception("Agent failed")
        raise HTTPException(502, "The agent could not answer. Please try again.")


@app.get("/health")
async def health():
    return {"status": "ok", "mcp_tools": sorted(t.name for t in await load_mcp_tools())}
