from typing import Any
import httpx
import logging

from mcp.server.fastmcp import FastMCP

# IMPORTANT: log to stderr, not stdout
logging.basicConfig(level=logging.INFO)

# Create MCP server with HTTP configuration for port 9002
mcp = FastMCP("weather", port=9002, stateless_http=True, json_response=True)

# Constants
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "mcp-weather-server/1.0"


async def make_nws_request(url: str) -> dict[str, Any] | None:
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/geo+json",
    }
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logging.error(f"NWS request failed: {e}")
            return None


def format_alert(feature: dict) -> str:
    props = feature.get("properties", {})
    return (
        f"Event: {props.get('event', 'Unknown')}\n"
        f"Area: {props.get('areaDesc', 'Unknown')}\n"
        f"Severity: {props.get('severity', 'Unknown')}\n"
        f"Description: {props.get('description', 'No description')}\n"
        f"Instructions: {props.get('instruction', 'None')}"
    )


@mcp.tool()
async def get_alerts(state: str):
    """
    Get active weather alerts for a US state (e.g., CA, NY).
    """
    url = f"{NWS_API_BASE}/alerts/active/area/{state.upper()}"
    data = await make_nws_request(url)

    if not data or "features" not in data:
        return {"error": "Unable to fetch alerts"}

    alerts = []
    for feature in data["features"]:
        props = feature.get("properties", {})
        alerts.append({
            "event": props.get("event"),
            "area": props.get("areaDesc"),
            "severity": props.get("severity"),
            "description": props.get("description"),
            "instructions": props.get("instruction"),
            "effective": props.get("effective"),
            "expires": props.get("expires"),
        })

    return {
        "state": state.upper(),
        "count": len(alerts),
        "alerts": alerts
    }

@mcp.tool()
async def get_forecast(latitude: float, longitude: float):
    """
    Get a weather forecast for a location.
    """
    points_url = f"{NWS_API_BASE}/points/{latitude},{longitude}"
    points_data = await make_nws_request(points_url)

    if not points_data:
        return {"error": "Unable to fetch grid data"}

    forecast_url = points_data["properties"].get("forecast")
    if not forecast_url:
        return {"error": "Forecast URL missing"}

    forecast_data = await make_nws_request(forecast_url)
    if not forecast_data:
        return {"error": "Unable to fetch forecast"}

    periods = []
    for p in forecast_data["properties"].get("periods", [])[:5]:
        periods.append({
            "name": p["name"],
            "temperature": p["temperature"],
            "temperature_unit": p["temperatureUnit"],
            "wind_speed": p["windSpeed"],
            "wind_direction": p["windDirection"],
            "short_forecast": p["shortForecast"],
            "detailed_forecast": p["detailedForecast"],
        })

    return {
        "location": {
            "latitude": latitude,
            "longitude": longitude
        },
        "periods": periods
    }

def main():
    # Run MCP server over HTTP on port 9002
    mcp.run(transport="streamable-http")

if __name__ == "__main__":
    main()
