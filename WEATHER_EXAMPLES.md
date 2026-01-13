# Weather Server API Examples

The weather server provides 2 tools for getting weather information from the US National Weather Service.

## Available Tools

1. **`get_alerts`** - Get active weather alerts for a US state
2. **`get_forecast`** - Get weather forecast for a location (latitude/longitude)

---

## Tool 1: Get Weather Alerts by State

### Endpoint
**POST** `http://localhost:8000/mcp/tool/call`

### Request Body
```json
{
  "server": "weather",
  "tool": "get_alerts",
  "arguments": {
    "state": "CA"
  }
}
```

### Parameters
- `state` (string, required): US state code (2 letters, e.g., "CA", "NY", "TX", "FL")

### Example Requests

#### Example 1: Get alerts for California
```bash
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "weather",
    "tool": "get_alerts",
    "arguments": {
      "state": "CA"
    }
  }'
```

#### Example 2: Get alerts for New York
```bash
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "weather",
    "tool": "get_alerts",
    "arguments": {
      "state": "NY"
    }
  }'
```

#### Example 3: Get alerts for Texas
```bash
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "weather",
    "tool": "get_alerts",
    "arguments": {
      "state": "TX"
    }
  }'
```

### Example Response
```json
{
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"state\": \"CA\", \"count\": 3, \"alerts\": [{\"event\": \"Heat Advisory\", \"area\": \"Los Angeles County\", \"severity\": \"Moderate\", \"description\": \"High temperatures expected...\", \"instructions\": \"Stay hydrated\", \"effective\": \"2024-01-15T10:00:00Z\", \"expires\": \"2024-01-15T20:00:00Z\"}, ...]}"
      }
    ]
  }
}
```

### Postman Setup
- **Method**: POST
- **URL**: `http://localhost:8000/mcp/tool/call`
- **Headers**: 
  - `Content-Type: application/json`
- **Body** (raw JSON):
```json
{
  "server": "weather",
  "tool": "get_alerts",
  "arguments": {
    "state": "CA"
  }
}
```

---

## Tool 2: Get Weather Forecast by Location

### Endpoint
**POST** `http://localhost:8000/mcp/tool/call`

### Request Body
```json
{
  "server": "weather",
  "tool": "get_forecast",
  "arguments": {
    "latitude": 37.7749,
    "longitude": -122.4194
  }
}
```

### Parameters
- `latitude` (float, required): Latitude of the location (-90 to 90)
- `longitude` (float, required): Longitude of the location (-180 to 180)

### Example Requests

#### Example 1: Forecast for San Francisco, CA
```bash
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "weather",
    "tool": "get_forecast",
    "arguments": {
      "latitude": 37.7749,
      "longitude": -122.4194
    }
  }'
```

#### Example 2: Forecast for New York City, NY
```bash
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "weather",
    "tool": "get_forecast",
    "arguments": {
      "latitude": 40.7128,
      "longitude": -74.0060
    }
  }'
```

#### Example 3: Forecast for Miami, FL
```bash
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "weather",
    "tool": "get_forecast",
    "arguments": {
      "latitude": 25.7617,
      "longitude": -80.1918
    }
  }'
```

#### Example 4: Forecast for Chicago, IL
```bash
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "weather",
    "tool": "get_forecast",
    "arguments": {
      "latitude": 41.8781,
      "longitude": -87.6298
    }
  }'
```

### Example Response
```json
{
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"location\": {\"latitude\": 37.7749, \"longitude\": -122.4194}, \"periods\": [{\"name\": \"Tonight\", \"temperature\": 58, \"temperature_unit\": \"F\", \"wind_speed\": \"5 mph\", \"wind_direction\": \"NW\", \"short_forecast\": \"Partly Cloudy\", \"detailed_forecast\": \"Partly cloudy with a low around 58...\"}, {\"name\": \"Wednesday\", \"temperature\": 72, \"temperature_unit\": \"F\", \"wind_speed\": \"10 mph\", \"wind_direction\": \"SW\", \"short_forecast\": \"Sunny\", \"detailed_forecast\": \"Sunny with a high near 72...\"}, ...]}"
      }
    ]
  }
}
```

### Postman Setup
- **Method**: POST
- **URL**: `http://localhost:8000/mcp/tool/call`
- **Headers**: 
  - `Content-Type: application/json`
- **Body** (raw JSON):
```json
{
  "server": "weather",
  "tool": "get_forecast",
  "arguments": {
    "latitude": 37.7749,
    "longitude": -122.4194
  }
}
```

---

## Common US Cities Coordinates Reference

| City | State | Latitude | Longitude |
|------|-------|----------|-----------|
| San Francisco | CA | 37.7749 | -122.4194 |
| Los Angeles | CA | 34.0522 | -118.2437 |
| New York | NY | 40.7128 | -74.0060 |
| Chicago | IL | 41.8781 | -87.6298 |
| Houston | TX | 29.7604 | -95.3698 |
| Phoenix | AZ | 33.4484 | -112.0740 |
| Philadelphia | PA | 39.9526 | -75.1652 |
| San Antonio | TX | 29.4241 | -98.4936 |
| San Diego | CA | 32.7157 | -117.1611 |
| Dallas | TX | 32.7767 | -96.7970 |
| Miami | FL | 25.7617 | -80.1918 |
| Seattle | WA | 47.6062 | -122.3321 |
| Boston | MA | 42.3601 | -71.0589 |
| Denver | CO | 39.7392 | -104.9903 |
| Washington DC | DC | 38.9072 | -77.0369 |

---

## Quick Test Script

Save this as `test_weather.sh`:

```bash
#!/bin/bash

echo "Testing Weather Server Tools..."
echo ""

echo "1. Getting weather alerts for California (CA)..."
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "weather",
    "tool": "get_alerts",
    "arguments": {"state": "CA"}
  }' | jq .

echo ""
echo "2. Getting forecast for San Francisco..."
curl -X POST http://localhost:8000/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{
    "server": "weather",
    "tool": "get_forecast",
    "arguments": {"latitude": 37.7749, "longitude": -122.4194}
  }' | jq .

echo ""
echo "Done!"
```

Run with: `bash test_weather.sh`

---

## Troubleshooting

### Error: "Server 'weather' not found"
- Make sure the weather server is running on port 9002
- Check: `curl http://localhost:9002/mcp`
- Verify the weather server is registered: `curl http://localhost:8000/mcp/servers`

### Error: "Tool 'get_alerts' not found"
- Check available tools: `curl http://localhost:8000/mcp/weather/tools`
- Make sure the weather server is properly started

### Empty or error responses
- The weather API only works for US locations
- For forecasts, make sure you're using valid US coordinates
- For alerts, use valid 2-letter US state codes (e.g., "CA", "NY", "TX")

---

## List Available Weather Tools

Check what tools are available:
```bash
curl http://localhost:8000/mcp/weather/tools
```

Response:
```json
{
  "server": "weather",
  "tools": [
    {
      "name": "get_alerts",
      "description": "Get active weather alerts for a US state (e.g., CA, NY).",
      "inputSchema": {...}
    },
    {
      "name": "get_forecast",
      "description": "Get a weather forecast for a location.",
      "inputSchema": {...}
    }
  ]
}
```
