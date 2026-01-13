from typing import Any
import logging

from mcp.server.fastmcp import FastMCP

# IMPORTANT: log to stderr, not stdout
logging.basicConfig(level=logging.INFO)

# Create MCP server with HTTP configuration for port 9001
mcp = FastMCP("math", port=9001, stateless_http=True, json_response=True)


@mcp.tool()
def add(a: float, b: float) -> dict[str, Any]:
    """
    Add two numbers together.
    
    Args:
        a: First number
        b: Second number
        
    Returns:
        Dictionary with the sum
    """
    result = a + b
    return {
        "operation": "add",
        "a": a,
        "b": b,
        "result": result
    }


@mcp.tool()
def subtract(a: float, b: float) -> dict[str, Any]:
    """
    Subtract b from a.
    
    Args:
        a: First number (minuend)
        b: Second number (subtrahend)
        
    Returns:
        Dictionary with the difference
    """
    result = a - b
    return {
        "operation": "subtract",
        "a": a,
        "b": b,
        "result": result
    }


@mcp.tool()
def multiply(a: float, b: float) -> dict[str, Any]:
    """
    Multiply two numbers.
    
    Args:
        a: First number
        b: Second number
        
    Returns:
        Dictionary with the product
    """
    result = a * b
    return {
        "operation": "multiply",
        "a": a,
        "b": b,
        "result": result
    }


@mcp.tool()
def divide(a: float, b: float) -> dict[str, Any]:
    """
    Divide a by b.
    
    Args:
        a: Dividend
        b: Divisor
        
    Returns:
        Dictionary with the quotient
    """
    if b == 0:
        return {
            "operation": "divide",
            "a": a,
            "b": b,
            "error": "Division by zero is not allowed",
            "result": None
        }
    result = a / b
    return {
        "operation": "divide",
        "a": a,
        "b": b,
        "result": result
    }


def main():
    # Run MCP server over HTTP on port 9001
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
