# Knowledge Base Query Examples

This guide shows how to query the RAG Knowledge Base server after adding it to the main backend.

## Prerequisites

1. ✅ KB server running on port 9003
2. ✅ KB server added via `/mcp/add` endpoint

## Step 1: Add the KB Server

First, add the KB server to the main backend:

```bash
curl -X POST http://localhost:8000/mcp/add \
  -H "Content-Type: application/json" \
  -d '{
    "name": "kb_server",
    "url": "http://localhost:9003/mcp",
    "knowledge_base_enabled": true,
    "description": "RAG knowledge base server using PDFs"
  }'
```

**Response:**
```json
{
  "status": "added",
  "server": "kb_server",
  "url": "http://localhost:9003/mcp",
  "metadata": {
    "url": "http://localhost:9003/mcp",
    "type": "dynamic",
    "knowledge_base_enabled": true,
    "description": "RAG knowledge base server using PDFs"
  }
}
```

---

## Step 2: Verify Server is Added

Check that the server is registered:

```bash
curl http://localhost:8000/mcp/servers
```

You should see `kb_server` in the servers list.

---

## Step 3: Check Available Tools

List tools from the KB server:

```bash
curl http://localhost:8000/mcp/kb_server/tools
```

---

## Step 4: Query the Knowledge Base

### Option 1: Using Knowledge Base Query Endpoint (Recommended)

Use the dedicated knowledge base query endpoint:

```bash
curl -X POST http://localhost:8000/mcp/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{
    "server": "kb_server",
    "query": "What is Python?",
    "max_results": 5
  }'
```

**Request Body:**
```json
{
  "server": "kb_server",
  "query": "What is Python?",
  "max_results": 5
}
```

**Parameters:**
- `server` (string, required): Name of the KB server (e.g., "kb_server")
- `query` (string, required): Your search query
- `max_results` (integer, optional): Maximum number of results (default: 10)

**Example Response:**
```json
{
  "result": {
    "server": "kb_server",
    "query": "What is Python?",
    "tool_used": "knowledge_query",
    "results": {
      "content": [
        {
          "type": "text",
          "text": "{\"results\": [{\"text\": \"Python is a high-level programming language...\", \"score\": 0.85}, ...]}"
        }
      ]
    }
  }
}
```

### Option 2: Using Tool Call Endpoint

If the KB server exposes a tool directly, you can call it:

```bash
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "kb_server",
    "tool": "knowledge_query",
    "arguments": {
      "query": "What is Python?",
      "max_results": 5
    }
  }'
```

---

## Example Queries

### Example 1: Basic Query
```bash
curl -X POST http://localhost:8000/mcp/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{
    "server": "kb_server",
    "query": "What is Python?",
    "max_results": 5
  }'
```

### Example 2: Query with More Results
```bash
curl -X POST http://localhost:8000/mcp/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{
    "server": "kb_server",
    "query": "How to use functions in Python?",
    "max_results": 10
  }'
```

### Example 3: Specific Topic Query
```bash
curl -X POST http://localhost:8000/mcp/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{
    "server": "kb_server",
    "query": "Python list comprehensions",
    "max_results": 3
  }'
```

---

## Postman Setup

### Knowledge Base Query

**Method:** POST  
**URL:** `http://localhost:8000/mcp/knowledge/query`  
**Headers:**
- `Content-Type: application/json`

**Body (raw JSON):**
```json
{
  "server": "kb_server",
  "query": "What is Python?",
  "max_results": 5
}
```

---

## Check Knowledge Base Status

Check if a server supports knowledge base queries:

```bash
curl http://localhost:8000/mcp/kb_server/knowledge/status
```

**Response:**
```json
{
  "server": "kb_server",
  "knowledge_base_enabled": true,
  "metadata": {
    "url": "http://localhost:9003/mcp",
    "type": "dynamic",
    "knowledge_base_enabled": true,
    "description": "RAG knowledge base server using PDFs"
  }
}
```

---

## Troubleshooting

### Error: "Server 'kb_server' not found"
- Make sure you added the server using `/mcp/add`
- Check the server name matches exactly (case-sensitive)
- Verify: `curl http://localhost:8000/mcp/servers`

### Error: "No suitable knowledge base tool found"
- The KB server needs to expose a tool with a name containing: "search", "query", "knowledge_base_query", "kb_query", or "search_knowledge"
- Check available tools: `curl http://localhost:8000/mcp/kb_server/tools`
- The KB server might need to be updated to expose tools properly

### Error: "Server does not support knowledge base queries"
- Make sure `knowledge_base_enabled: true` was set when adding the server
- Check status: `curl http://localhost:8000/mcp/kb_server/knowledge/status`

### Empty Results
- The KB server might not have loaded PDFs yet
- Check KB server logs for initialization errors
- Verify the PDF URLs are accessible

---

## Quick Test Script

Save this as `test_kb.sh`:

```bash
#!/bin/bash

echo "Testing Knowledge Base Server..."
echo ""

echo "1. Adding KB server..."
curl -X POST http://localhost:8000/mcp/add \
  -H "Content-Type: application/json" \
  -d '{
    "name": "kb_server",
    "url": "http://localhost:9003/mcp",
    "knowledge_base_enabled": true,
    "description": "RAG knowledge base server"
  }' | jq .

echo ""
echo "2. Checking servers..."
curl http://localhost:8000/mcp/servers | jq .

echo ""
echo "3. Querying knowledge base..."
curl -X POST http://localhost:8000/mcp/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{
    "server": "kb_server",
    "query": "What is Python?",
    "max_results": 3
  }' | jq .

echo ""
echo "Done!"
```

Run with: `bash test_kb.sh`
