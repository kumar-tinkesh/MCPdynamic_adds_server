import anyio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import json

async def main():
    # Configure how to start the MCP server
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "weatherServer.py"],
        cwd="/Users/macbook/Desktop/MCP/weather"
    )

    # Start server + connect client
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()

            # ---- List available tools ----
            tools = await session.list_tools()
            print("\nAvailable tools:")
            for tool in tools.tools:
                print(f"- {tool.name}: {tool.description}")

            # ---- Call get_alerts ----
            print("\nCalling get_alerts('CA'):\n")
            alerts = await session.call_tool(
                "get_alerts",
                {"state": "CA"}
            )
            raw_text = alerts.content[0].text
            data = json.loads(raw_text)
            print(json.dumps(data, indent=3))

            # ---- Call get_forecast ----
            print("\nCalling get_forecast(40.7128, -74.0060):\n")
            forecast = await session.call_tool(
                "get_forecast",
                {"latitude": 40.7128, "longitude": -74.0060}
            )
            raw_text = forecast.content[0].text
            forecast_data = json.loads(raw_text)
            print(json.dumps(forecast_data, indent=3))



if __name__ == "__main__":
    anyio.run(main)
