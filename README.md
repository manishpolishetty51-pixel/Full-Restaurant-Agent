# Restaurant Agent: an LLM that uses MCP tools

A chat app where a language model decides which tools to call. It shows an agent using a **local tool** together with **tools from an MCP server**.

## How an agent works

```text
You ask  --->  LLM  --- picks a tool and its arguments --->  tool runs
                ^                                                |
                +----------------- tool result ------------------+
                |
                +--- when it has enough, it replies to you
```

No code decides which tool to use. The model chooses from each tool's **name**, **description** and **argument types**, and may call several tools for one question.

## Tools

| Tool | Source | What it does |
|---|---|---|
| `get_restaurant_details` | Local, [backend/tools.py](backend/tools.py) | Address, phone, hours, speciality |
| `search_restaurants_by_cuisine` | MCP server | Restaurants for a cuisine |
| `get_specialities` | MCP server | Signature dishes and who serves them |
| `check_reservation_availability` | MCP server | Whether a date is free |

The MCP tools come from [mcp-basics](https://github.com/manishpolishetty51-pixel/mcp-basics).

All data is sample data. Availability exists only for **15 to 17 November 2024**, and nothing is actually booked.

## The code to read

| File | What to look for |
|---|---|
| [backend/tools.py](backend/tools.py) | A local tool: a function with `@tool` and a docstring |
| [backend/mcp_tools.py](backend/mcp_tools.py) | The MCP client: list the server's tools, then call them |
| [backend/agent.py](backend/agent.py) | The agent: model + tools + system prompt |
| [backend/main.py](backend/main.py) | The API around the agent |

## Requirements

- Python 3.10 or newer
- Node.js 18 or newer
- A Google Gemini API key

## Setup

```bash
git clone https://github.com/manishpolishetty51-pixel/Full-Restaurant-Agent.git
cd Full-Restaurant-Agent/backend
python -m venv .venv
```

Activate the environment:

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Create `backend/.env`. Never commit this file.

```ini
GOOGLE_API_KEY=your-gemini-key
MCP_SERVER_URL=https://mcp-basics.onrender.com/mcp
```

## Run it

**Terminal 1, backend** (from `backend/`):

```bash
uvicorn main:app --reload
```

**Terminal 2, frontend** (from `frontend/`):

```bash
npm install
npm run dev
```

Open the address Vite prints, usually http://localhost:5173. Each answer shows the tools the model picked, with their arguments and results.

The hosted MCP server may take about a minute to wake up on the first request.

## Use your own MCP server

In `mcp-basics/backend`:

```bash
python mcp_server.py --http
```

Set this in the agent's `backend/.env` and restart the backend:

```ini
MCP_SERVER_URL=http://127.0.0.1:8080/mcp
```

http://localhost:8000/health lists the MCP tools the agent can see.

## Things to ask

| Question | What to watch |
|---|---|
| "Show me Italian restaurants" | One MCP tool |
| "Where can I eat biryani, and what is the address of the best rated one?" | An MCP tool, then the local tool |
| "Is Golden Wok free for 4 on 15 November 2024?" | The model fills in the arguments from your sentence |
| "Book me a table" | The model asks for what is missing |
| "What's the weather?" | No tool at all |

Model replies vary, so the exact tool choices can differ.

## Exercise: add a tool

Add a function to [backend/tools.py](backend/tools.py) with `@tool` and a clear docstring, then add it to the tool list in [backend/agent.py](backend/agent.py). The model can now choose it.

To add an MCP tool, publish it in `mcp-basics`, then add its name to `ALLOWED` in [backend/mcp_tools.py](backend/mcp_tools.py).

## Environment variables

| Variable | Needed | Used for |
|---|---|---|
| `GOOGLE_API_KEY` | Yes | The model |
| `MCP_SERVER_URL` | No | Defaults to the hosted server |
| `MODEL` | No | Model to use, default `google_genai:gemini-3.5-flash-lite` |
| `LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT` | No | Trace each model and tool step in LangSmith |
| `CORS_ORIGINS` | No | Web origins allowed to call the API (default: all) |

The frontend calls `http://localhost:8000`. To change it, copy `frontend/.env.example` to `frontend/.env` and edit `VITE_API_URL`.

## Deploying

The API has no authentication or rate limit, and every chat message spends model credits.
