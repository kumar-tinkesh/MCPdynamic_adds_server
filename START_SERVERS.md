# How to Start All Servers

The MCP backend requires **3 servers** to be running:

1. **Math Server** (port 9001)
2. **Weather Server** (port 9002)  
3. **Main Backend Server** (port 8000)

## Option 1: Use the Startup Script (Recommended)

```bash
cd /Users/macbook/Desktop/MCP
./start_servers.sh
```

This will start all three servers in the background.

## Option 2: Start Servers Manually (3 Terminal Windows)

### Terminal 1 - Math Server
```bash
cd /Users/macbook/Desktop/MCP
python math/mathServer.py
```
You should see: Server running on port 9001

### Terminal 2 - Weather Server
```bash
cd /Users/macbook/Desktop/MCP
python weather/weatherServer.py
```
You should see: Server running on port 9002

### Terminal 3 - Main Backend Server
```bash
cd /Users/macbook/Desktop/MCP/src
python main.py
```

You should see output like:
```
✔ Static MCP server loaded: math
✔ Static MCP server loaded: weather
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Important**: Start the math and weather servers **before** starting the main backend server, so they can connect during startup.

## Verify Servers Are Running

Check if servers are listening on their ports:
```bash
lsof -i :9001  # Math server
lsof -i :9002  # Weather server
lsof -i :8000  # Main backend
```

Test the API:
```bash
# Health check
curl http://localhost:8000/health

# List servers (should show math and weather)
curl http://localhost:8000/mcp/servers
```

## Troubleshooting

### Empty servers list
If `/mcp/servers` returns an empty list:
1. ✅ Check that math server is running: `curl http://localhost:9001/mcp`
2. ✅ Check that weather server is running: `curl http://localhost:9002/mcp`
3. ✅ Restart the main backend server (it connects to MCP servers during startup)

### Connection errors
If you see "⚠ MCP server unavailable" in the main server logs:
- The MCP servers (math/weather) are not running or not accessible
- Make sure they're started before the main backend server
- Check for port conflicts: `lsof -i :9001` and `lsof -i :9002`

### Port already in use
If a port is already in use:
```bash
# Find process using port 9001
lsof -i :9001

# Kill it (replace PID with actual process ID)
kill -9 <PID>
```

## Stop All Servers

```bash
# Option 1: Kill by process name
pkill -f mathServer.py
pkill -f weatherServer.py
pkill -f "python.*main.py"

# Option 2: Kill by port
lsof -ti:9001 | xargs kill -9
lsof -ti:9002 | xargs kill -9
lsof -ti:8000 | xargs kill -9
```
