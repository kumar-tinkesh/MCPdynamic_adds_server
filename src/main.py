import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import asyncio

import sys
from pathlib import Path

# Add src directory to path for imports when running directly
src_dir = Path(__file__).parent
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from mcp_manager import MCPManager

# ---------------------------
# STATIC MCP SERVERS (Startup)
# ---------------------------

STATIC_MCP_SERVERS = {
    "math": "http://localhost:9001/mcp",
    "weather": "http://localhost:9002/mcp",
}

# Create MCP manager instance
mcp_manager = MCPManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    async def init_server(name: str, url: str):
        try:
            # 🔒 Shield the actual MCP call
            await asyncio.shield(
                app.state.mcp_manager.add_server(
                    name,
                    url,
                    metadata={
                        "url": url,
                        "type": "static",
                        "knowledge_base_enabled": True,
                    },
                )
            )
            print(f"✔ Static MCP server loaded: {name}")

        except Exception as e:
            print(f"⚠ MCP server unavailable: {name} ({e})")

    # Create and await all initialization tasks
    tasks = [
        asyncio.create_task(init_server(name, url))
        for name, url in STATIC_MCP_SERVERS.items()
    ]
    
    # Wait for all tasks to complete (with return_exceptions=True so one failure doesn't stop others)
    await asyncio.gather(*tasks, return_exceptions=True)

    yield

app = FastAPI(
    title="MCP Backend Agent",
    description="MCP server manager with dynamic MCP server support",
    version="1.0.0",
    lifespan=lifespan
)

# Store MCP manager in app state
app.state.mcp_manager = mcp_manager

# ---------------------------
# API MODELS
# ---------------------------

class MCPServerRequest(BaseModel):
    name: str
    url: str
    knowledge_base_enabled: Optional[bool] = True
    description: Optional[str] = None


class ToolCallRequest(BaseModel):
    server: str
    tool: str
    arguments: Dict[str, Any]


class KnowledgeBaseQueryRequest(BaseModel):
    server: str
    query: str
    max_results: Optional[int] = 10

# ---------------------------
# DYNAMIC MCP SERVER ENDPOINTS
# ---------------------------

@app.post("/mcp/add")
async def add_mcp_server(req: MCPServerRequest):
    """
    Dynamically add MCP server at runtime via URL
    
    Example:
    {
        "name": "knowledge_base",
        "url": "http://localhost:9003/mcp",
        "knowledge_base_enabled": true,
        "description": "Company knowledge base server"
    }
    """
    try:
        metadata = {
            "url": req.url,
            "type": "dynamic",
            "knowledge_base_enabled": req.knowledge_base_enabled,
            "description": req.description
        }
        await app.state.mcp_manager.add_server(req.name, req.url, metadata)
        return {
            "status": "added",
            "server": req.name,
            "url": req.url,
            "metadata": metadata
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/mcp/{server_name}")
async def remove_mcp_server(server_name: str):
    """Remove a dynamically added MCP server"""
    try:
        await app.state.mcp_manager.remove_server(server_name)
        return {"status": "removed", "server": server_name}
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/mcp/servers")
def list_servers():
    """List all registered MCP servers (static and dynamic)"""
    return app.state.mcp_manager.list_servers()


@app.get("/mcp/tools/all")
async def list_all_tools():
    """List all tools from all servers"""
    try:
        tools = await app.state.mcp_manager.list_all_tools()
        return {"tools": tools}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/mcp/{server}/tools")
async def list_tools(server: str):
    """List tools available from a specific server"""
    try:
        tools = await app.state.mcp_manager.list_tools(server)
        return {"server": server, "tools": tools}
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/mcp/tool/call")
async def call_tool(req: ToolCallRequest):
    """
    Call a tool on a specific MCP server
    
    Example:
    {
        "server": "math",
        "tool": "add",
        "arguments": {"a": 5, "b": 3}
    }
    """
    try:
        result = await app.state.mcp_manager.call_tool(
            req.server,
            req.tool,
            req.arguments
        )
        return {"result": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ---------------------------
# KNOWLEDGE BASE QUERY ENDPOINTS
# ---------------------------

@app.post("/mcp/knowledge/query")
async def query_knowledge_base(req: KnowledgeBaseQueryRequest):
    """
    Query knowledge base from a dynamic MCP server
    
    This endpoint allows you to query knowledge bases from dynamically
    added MCP servers at runtime.
    
    Example:
    {
        "server": "knowledge_base",
        "query": "What is the company policy on remote work?",
        "max_results": 5
    }
    """
    try:
        result = await app.state.mcp_manager.query_knowledge_base(
            req.server,
            req.query,
            req.max_results
        )
        return {"result": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/mcp/{server}/knowledge/status")
async def check_knowledge_base_status(server: str):
    """Check if a server supports knowledge base queries"""
    try:
        servers_info = app.state.mcp_manager.list_servers()
        if server not in servers_info["servers"]:
            raise ValueError(f"Server '{server}' not found")
        
        metadata = servers_info["metadata"].get(server, {})
        kb_enabled = metadata.get("knowledge_base_enabled", False)
        
        return {
            "server": server,
            "knowledge_base_enabled": kb_enabled,
            "metadata": metadata
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

# ---------------------------
# HEALTH CHECK
# ---------------------------

@app.get("/health")
def health_check():
    """Health check endpoint"""
    servers_info = app.state.mcp_manager.list_servers()
    return {
        "status": "healthy",
        "mcp_servers": len(servers_info["servers"]),
        "servers": servers_info["servers"]
    }

# ---------------------------
# RUN SERVER
# ---------------------------

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
