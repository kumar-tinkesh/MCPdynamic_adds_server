# MCP Backend Agent

A comprehensive MCP server manager with static tools and dynamic server support for knowledge base queries.

## Features

1. **Static Tools**: Built-in tools that don't require external MCP servers
   - `add_numbers`: Add multiple numbers together

2. **Dynamic MCP Servers**: Add MCP servers at runtime via URL
   - Support for knowledge base queries
   - Extensible architecture for future tools

3. **Knowledge Base Queries**: Query knowledge bases from dynamically added MCP servers

## API Endpoints

### Static Tools

- `GET /tools/static` - List all static tools
- `POST /tools/static/add_numbers` - Add numbers together
  ```json
  {
    "numbers": [1, 2, 3, 4, 5]
  }
  ```

### Dynamic MCP Servers

- `POST /mcp/add` - Add a new MCP server dynamically
  ```json
  {
    "name": "knowledge_base",
    "url": "http://localhost:9003/mcp",
    "knowledge_base_enabled": true,
    "description": "Company knowledge base"
  }
  ```

- `GET /mcp/servers` - List all registered servers
- `GET /mcp/tools/all` - List all tools from all servers
- `GET /mcp/{server}/tools` - List tools from a specific server
- `DELETE /mcp/{server}` - Remove a server

### Tool Execution

- `POST /mcp/tool/call` - Call a tool on a server
  ```json
  {
    "server": "math",
    "tool": "add",
    "arguments": {"a": 5, "b": 3}
  }
  ```

### Knowledge Base Queries

- `POST /mcp/knowledge/query` - Query knowledge base
  ```json
  {
    "server": "knowledge_base",
    "query": "What is the company policy on remote work?",
    "max_results": 10
  }
  ```

- `GET /mcp/{server}/knowledge/status` - Check knowledge base support

### Health Check

- `GET /health` - Health check endpoint

## Running the Server

```bash
# From the src directory
cd src
python main.py

# Or as a module from project root
python -m src.main
```

The server will start on `http://0.0.0.0:8000`

## Example Usage

### 1. Use Static Tool (Add Numbers)
```bash
curl -X POST http://localhost:8000/tools/static/add_numbers \
  -H "Content-Type: application/json" \
  -d '{"numbers": [10, 20, 30, 40]}'
```

### 2. Add Dynamic MCP Server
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

### 3. Query Knowledge Base
```bash
curl -X POST http://localhost:8000/mcp/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{
    "server": "kb_server",
    "query": "What are the company policies?",
    "max_results": 5
  }'
```

### 4. List All Servers
```bash
curl http://localhost:8000/mcp/servers
```

### 5. List All Tools
```bash
curl http://localhost:8000/mcp/tools/all
```

## Architecture

- `mcp_manager.py`: Core MCP server manager with knowledge base support
- `static_tools.py`: Built-in static tools
- `main.py`: FastAPI application with all endpoints

## Extending with New Tools

### Adding Static Tools

1. Add your tool function to `static_tools.py`:
```python
@staticmethod
async def your_tool(param: str) -> Dict[str, Any]:
    # Your implementation
    return {"result": "..."}
```

2. Register it in `list_tools()` method

### Adding Dynamic MCP Servers

Simply use the `/mcp/add` endpoint with the server URL. The system will automatically:
- Connect to the server
- Discover available tools
- Enable knowledge base queries if supported
