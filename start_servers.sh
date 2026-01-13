#!/bin/bash

# Script to start all MCP servers
# This script starts the math server, weather server, and main backend server

echo "Starting MCP Servers..."
echo ""

# Function to check if a port is in use
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        echo "⚠️  Port $1 is already in use"
        return 1
    else
        return 0
    fi
}

# Start Math Server (port 9001)
if check_port 9001; then
    echo "🚀 Starting Math Server on port 9001..."
    cd "$(dirname "$0")"
    python math/mathServer.py &
    MATH_PID=$!
    echo "   Math Server PID: $MATH_PID"
    sleep 2  # Give it time to start
else
    echo "   Math Server already running or port 9001 in use"
    MATH_PID=""
fi

# Start Weather Server (port 9002)
if check_port 9002; then
    echo "🚀 Starting Weather Server on port 9002..."
    cd "$(dirname "$0")"
    python weather/weatherServer.py &
    WEATHER_PID=$!
    echo "   Weather Server PID: $WEATHER_PID"
    sleep 2  # Give it time to start
else
    echo "   Weather Server already running or port 9002 in use"
    WEATHER_PID=""
fi

# Start Main Backend Server (port 8000)
if check_port 8000; then
    echo "🚀 Starting Main Backend Server on port 8000..."
    cd "$(dirname "$0")/src"
    python main.py &
    MAIN_PID=$!
    echo "   Main Backend Server PID: $MAIN_PID"
    sleep 3  # Give it time to connect to MCP servers
else
    echo "   Main Backend Server already running or port 8000 in use"
    MAIN_PID=""
fi

echo ""
echo "✅ All servers started!"
echo ""
echo "Server PIDs:"
[ -n "$MATH_PID" ] && echo "  Math Server: $MATH_PID"
[ -n "$WEATHER_PID" ] && echo "  Weather Server: $WEATHER_PID"
[ -n "$MAIN_PID" ] && echo "  Main Backend: $MAIN_PID"
echo ""
echo "To stop all servers, run:"
echo "  kill $MATH_PID $WEATHER_PID $MAIN_PID"
echo ""
echo "Or use: pkill -f mathServer.py; pkill -f weatherServer.py; pkill -f 'python.*main.py'"
echo ""
echo "Test the API:"
echo "  curl http://localhost:8000/health"
echo "  curl http://localhost:8000/mcp/servers"
