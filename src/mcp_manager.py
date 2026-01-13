from typing import Dict, Any, List, Optional
from contextlib import AsyncExitStack
import httpx
from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.types import InitializeResult


class MCPManager:
    """
    Central MCP Client Manager
    - Supports static tools (built-in)
    - Supports static MCP servers (startup)
    - Supports dynamic MCP servers (runtime via API)
    - Supports knowledge base queries from dynamic servers
    """

    def __init__(self):
        self.servers: Dict[str, ClientSession] = {}
        self.server_metadata: Dict[str, Dict[str, Any]] = {}  # Store server metadata
        self._exit_stacks: Dict[str, AsyncExitStack] = {}  # Store exit stacks for cleanup

    async def add_server(self, name: str, url: str, metadata: Optional[Dict[str, Any]] = None):
        """
        Add MCP server dynamically or statically
        
        Args:
            name: Server identifier
            url: MCP server URL
            metadata: Optional metadata (e.g., description, type, knowledge_base_enabled)
        """
        if name in self.servers:
            raise ValueError(f"MCP server '{name}' already exists")

        # Create exit stack to manage async contexts
        exit_stack = AsyncExitStack()
        await exit_stack.__aenter__()

        try:
            # Create HTTP client transport
            transport_context = streamable_http_client(url)
            read_stream, write_stream, get_session_id = await exit_stack.enter_async_context(transport_context)

            # Create client session
            session_context = ClientSession(read_stream, write_stream)
            client = await exit_stack.enter_async_context(session_context)

            # Initialize MCP handshake
            init_result: InitializeResult = await client.initialize()

            self.servers[name] = client
            self._exit_stacks[name] = exit_stack
            self.server_metadata[name] = metadata or {
                "url": url,
                "type": "dynamic",
                "knowledge_base_enabled": True,  # Assume knowledge base support by default
                "server_info": init_result.server_info.model_dump() if init_result.server_info else None,
                "capabilities": init_result.capabilities.model_dump() if init_result.capabilities else None
            }
        except (httpx.ConnectError, httpx.TimeoutException, ConnectionError) as e:
            # Connection errors - clean up and re-raise with a clearer message
            try:
                await exit_stack.__aexit__(type(e), e, e.__traceback__)
            except Exception:
                pass  # Ignore cleanup errors
            raise ConnectionError(f"Failed to connect to MCP server at {url}: {e}")
        except Exception as e:
            # Other errors - clean up and re-raise
            try:
                await exit_stack.__aexit__(type(e), e, e.__traceback__)
            except Exception:
                pass  # Ignore cleanup errors
            raise

    def list_servers(self) -> Dict[str, Any]:
        """List all registered servers with their metadata"""
        return {
            "servers": list(self.servers.keys()),
            "metadata": self.server_metadata
        }

    async def list_tools(self, server_name: str):
        """List tools available from a specific server"""
        if server_name not in self.servers:
            raise ValueError(f"Server '{server_name}' not found")

        client = self.servers[server_name]
        result = await client.list_tools()
        # Convert to list of dicts for JSON serialization
        tools = []
        if result.tools:
            for tool in result.tools:
                tools.append({
                    "name": tool.name,
                    "description": tool.description,
                    "inputSchema": tool.inputSchema.model_dump() if hasattr(tool.inputSchema, 'model_dump') else tool.inputSchema
                })
        return tools

    async def call_tool(
        self,
        server_name: str,
        tool_name: str,
        arguments: Dict[str, Any],
    ):
        """Call a tool on a specific server"""
        if server_name not in self.servers:
            raise ValueError(f"Server '{server_name}' not found")

        client = self.servers[server_name]
        result = await client.call_tool(tool_name, arguments)
        
        # Convert result to dict for JSON serialization
        if hasattr(result, 'content'):
            return {
                "content": [
                    {
                        "type": item.type,
                        "text": item.text if hasattr(item, 'text') else str(item)
                    } for item in result.content
                ] if result.content else []
            }
        return result.model_dump() if hasattr(result, 'model_dump') else str(result)

    async def query_knowledge_base(
        self,
        server_name: str,
        query: str,
        max_results: int = 10
    ) -> Dict[str, Any]:
        """
        Query knowledge base from a dynamic MCP server
        
        Args:
            server_name: Name of the MCP server
            query: Search query string
            max_results: Maximum number of results to return
            
        Returns:
            Dictionary with query results
        """
        if server_name not in self.servers:
            raise ValueError(f"Server '{server_name}' not found")

        # Check if server supports knowledge base queries
        metadata = self.server_metadata.get(server_name, {})
        if not metadata.get("knowledge_base_enabled", True):
            raise ValueError(f"Server '{server_name}' does not support knowledge base queries")

        # Try common knowledge base tool names
        knowledge_tools = ["search", "query", "knowledge_base_query", "kb_query", "search_knowledge"]
        
        client = self.servers[server_name]
        available_tools = await self.list_tools(server_name)
        
        # Find a suitable knowledge base tool
        tool_to_use = None
        for tool in available_tools:
            tool_name = tool.get("name", "").lower()
            if any(kb_tool in tool_name for kb_tool in knowledge_tools):
                tool_to_use = tool.get("name")
                break
        
        if not tool_to_use:
            # Try to use the first available tool or a generic search
            if available_tools:
                tool_to_use = available_tools[0].get("name")
            else:
                raise ValueError(f"No suitable knowledge base tool found on server '{server_name}'")

        # Call the knowledge base tool
        arguments = {
            "query": query,
            "max_results": max_results
        }
        
        # Some tools might use different parameter names
        result = await self.call_tool(server_name, tool_to_use, arguments)
        
        return {
            "server": server_name,
            "query": query,
            "tool_used": tool_to_use,
            "results": result
        }

    async def list_all_tools(self) -> Dict[str, Any]:
        """List all tools from all servers"""
        all_tools = {}
        
        for server_name in self.servers.keys():
            try:
                tools = await self.list_tools(server_name)
                all_tools[server_name] = tools
            except Exception as e:
                all_tools[server_name] = {"error": str(e)}
        
        return all_tools

    async def remove_server(self, name: str):
        """Remove a server from the manager"""
        if name not in self.servers:
            raise ValueError(f"Server '{name}' not found")
        
        # Clean up exit stack (closes transport and session)
        if name in self._exit_stacks:
            exit_stack = self._exit_stacks[name]
            try:
                await exit_stack.__aexit__(None, None, None)
            except Exception:
                pass
            del self._exit_stacks[name]
        
        # Clean up client connection
        del self.servers[name]
        if name in self.server_metadata:
            del self.server_metadata[name]
