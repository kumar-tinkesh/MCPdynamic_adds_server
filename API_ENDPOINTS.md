# API Endpoints for Postman Testing

Base URL: `http://localhost:8000`

## 1. Health Check
**GET** `/health`
- **Description**: Check server health and list registered MCP servers
- **Response**: 
```json
{
  "status": "healthy",
  "mcp_servers": 2,
  "servers": ["math", "weather"]
}
```

**Postman/curl:**
```bash
curl http://localhost:8000/health
```

---

## 2. List All MCP Servers
**GET** `/mcp/servers`
- **Description**: List all registered MCP servers (static and dynamic)
- **Response**:
```json
{
  "servers": ["math", "weather"],
  "metadata": {
    "math": {
      "url": "http://localhost:9001/mcp",
      "type": "static",
      "knowledge_base_enabled": true
    },
    "weather": {
      "url": "http://localhost:9002/mcp",
      "type": "static",
      "knowledge_base_enabled": true
    }
  }
}
```

**Postman/curl:**
```bash
curl http://localhost:8000/mcp/servers
```

---

## 3. List All Tools from All Servers
**GET** `/mcp/tools/all`
- **Description**: List all tools available from all registered servers
- **Response**:
```json
{
  "tools": {
    "math": [
      {
        "name": "add",
        "description": "Add two numbers together.",
        "inputSchema": {...}
      },
      {
        "name": "subtract",
        "description": "Subtract b from a.",
        "inputSchema": {...}
      }
    ],
    "weather": [
      {
        "name": "get_alerts",
        "description": "Get active weather alerts for a US state (e.g., CA, NY).",
        "inputSchema": {...}
      }
    ]
  }
}
```

**Postman/curl:**
```bash
curl http://localhost:8000/mcp/tools/all
```

---

## 4. List Tools from Specific Server
**GET** `/mcp/{server}/tools`
- **Description**: List tools available from a specific server
- **Path Parameters**: `server` (e.g., "math", "weather")
- **Response**:
```json
{
  "server": "math",
  "tools": [
    {
      "name": "add",
      "description": "Add two numbers together.",
      "inputSchema": {...}
    },
    {
      "name": "subtract",
      "description": "Subtract b from a.",
      "inputSchema": {...}
    },
    {
      "name": "multiply",
      "description": "Multiply two numbers.",
      "inputSchema": {...}
    },
    {
      "name": "divide",
      "description": "Divide a by b.",
      "inputSchema": {...}
    }
  ]
}
```

**Postman/curl:**
```bash
# Math server tools
curl http://localhost:8000/mcp/math/tools

# Weather server tools
curl http://localhost:8000/mcp/weather/tools
```

---

## 5. Call a Tool on a Server
**POST** `/mcp/tool/call`
- **Description**: Call a tool on a specific MCP server
- **Request Body**:
```json
{
  "server": "math",
  "tool": "add",
  "arguments": {
    "a": 5,
    "b": 3
  }
}
```

**Response**:
```json
{
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"operation\": \"add\", \"a\": 5.0, \"b\": 3.0, \"result\": 8.0}"
      }
    ]
  }
}
```

**Postman/curl:**
```bash
# Math: Add
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "math",
    "tool": "add",
    "arguments": {"a": 5, "b": 3}
  }'

# Math: Subtract
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "math",
    "tool": "subtract",
    "arguments": {"a": 10, "b": 4}
  }'

# Math: Multiply
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "math",
    "tool": "multiply",
    "arguments": {"a": 6, "b": 7}
  }'

# Math: Divide
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "math",
    "tool": "divide",
    "arguments": {"a": 20, "b": 4}
  }'

# Weather: Get Alerts
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "weather",
    "tool": "get_alerts",
    "arguments": {"state": "CA"}
  }'

# Weather: Get Forecast
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "weather",
    "tool": "get_forecast",
    "arguments": {"latitude": 37.7749, "longitude": -122.4194}
  }'
```

---

## 6. Add a Dynamic MCP Server
**POST** `/mcp/add`
- **Description**: Dynamically add an MCP server at runtime via URL
- **Request Body**:
```json
{
  "name": "my_server",
  "url": "http://localhost:9003/mcp",
  "knowledge_base_enabled": true,
  "description": "My custom MCP server"
}
```

**Response**:
```json
{
  "status": "added",
  "server": "my_server",
  "url": "http://localhost:9003/mcp",
  "metadata": {
    "url": "http://localhost:9003/mcp",
    "type": "dynamic",
    "knowledge_base_enabled": true,
    "description": "My custom MCP server"
  }
}
```

**Postman/curl:**
```bash
curl -X POST http://localhost:8000/mcp/add \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my_server",
    "url": "http://localhost:9003/mcp",
    "knowledge_base_enabled": true,
    "description": "My custom MCP server"
  }'
```

---

## 7. Remove a Dynamic MCP Server
**DELETE** `/mcp/{server_name}`
- **Description**: Remove a dynamically added MCP server
- **Path Parameters**: `server_name` (e.g., "my_server")
- **Response**:
```json
{
  "status": "removed",
  "server": "my_server"
}
```

**Postman/curl:**
```bash
curl -X DELETE http://localhost:8000/mcp/my_server
```

---

## 8. Check Knowledge Base Status
**GET** `/mcp/{server}/knowledge/status`
- **Description**: Check if a server supports knowledge base queries
- **Path Parameters**: `server` (e.g., "math", "weather")
- **Response**:
```json
{
  "server": "math",
  "knowledge_base_enabled": true,
  "metadata": {
    "url": "http://localhost:9001/mcp",
    "type": "static",
    "knowledge_base_enabled": true
  }
}
```

**Postman/curl:**
```bash
curl http://localhost:8000/mcp/math/knowledge/status
curl http://localhost:8000/mcp/weather/knowledge/status
```

---

## 9. Query Knowledge Base
**POST** `/mcp/knowledge/query`
- **Description**: Query knowledge base from a dynamic MCP server
- **Request Body**:
```json
{
  "server": "my_server",
  "query": "What is the company policy on remote work?",
  "max_results": 10
}
```

**Response**:
```json
{
  "result": {
    "server": "my_server",
    "query": "What is the company policy on remote work?",
    "tool_used": "search",
    "results": {...}
  }
}
```

**Postman/curl:**
```bash
curl -X POST http://localhost:8000/mcp/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{
    "server": "my_server",
    "query": "What is the company policy?",
    "max_results": 10
  }'
```

---

## Testing Checklist for Postman

### Prerequisites
1. ✅ Math server running on port 9001
2. ✅ Weather server running on port 9002
3. ✅ Main backend server running on port 8000

**⚠️ IMPORTANT**: You must start the math and weather servers **BEFORE** starting the main backend server, otherwise the servers list will be empty!

See `START_SERVERS.md` for instructions on starting all servers.

### Test Order
1. **Health Check** - GET `/health`
2. **List Servers** - GET `/mcp/servers`
3. **List All Tools** - GET `/mcp/tools/all`
4. **List Math Tools** - GET `/mcp/math/tools`
5. **List Weather Tools** - GET `/mcp/weather/tools`
6. **Call Math Add** - POST `/mcp/tool/call` (math, add)
7. **Call Math Subtract** - POST `/mcp/tool/call` (math, subtract)
8. **Call Weather Alerts** - POST `/mcp/tool/call` (weather, get_alerts)
9. **Check KB Status** - GET `/mcp/math/knowledge/status`
10. **Add Dynamic Server** - POST `/mcp/add` (optional, if you have another server)
11. **Remove Dynamic Server** - DELETE `/mcp/{server_name}` (optional)

---

## API Documentation
Once the server is running, you can also view interactive API documentation at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
