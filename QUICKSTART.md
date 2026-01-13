# Quick Start Guide

## Installation

Make sure you have `uv` installed. Then install dependencies:

```bash
# From project root
uv sync
```

Or if dependencies aren't installed yet:

```bash
uv add mcp fastapi uvicorn httpx
```

## Running the Server

**Option 1: Using uv run (recommended)**

From the `src` directory:

```bash
cd src
uv run --no-project main.py
```

Or install dependencies first, then run directly:

```bash
# Install dependencies
uv pip install -r requirements.txt

# Then run with Python
cd src
python main.py
```

**Option 2: Using the virtual environment directly**

If you're already in the `.mcpServerEnv` virtual environment:

```bash
cd src
python main.py
```

The server will start on `http://0.0.0.0:8000`

## Testing the Static Tool

```bash
curl -X POST http://localhost:8000/tools/static/add_numbers \
  -H "Content-Type: application/json" \
  -d '{"numbers": [10, 20, 30, 40]}'
```

## Adding a Dynamic MCP Server

```bash
curl -X POST http://localhost:8000/mcp/add \
  -H "Content-Type: application/json" \
  -d '{
    "name": "kb_server",
    "url": "http://localhost:9003/mcp",
    "knowledge_base_enabled": true,
    "description": "Knowledge base server"
  }'
```

## Querying Knowledge Base

```bash
curl -X POST http://localhost:8000/mcp/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{
    "server": "kb_server",
    "query": "What are the company policies?",
    "max_results": 5
  }'
```

## View API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
