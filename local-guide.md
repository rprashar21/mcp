# Local Development Guide

This guide covers local development, running the MCP server, and understanding the architecture decisions.

## Table of Contents
- [Why Asyncio?](#why-asyncio)
- [Running the Server](#running-the-server)
- [Local vs Remote Server](#local-vs-remote-server)
- [MCP Inspector](#mcp-inspector)
- [Error Handling](#error-handling)
- [Database Operations](#database-operations)

## Why Asyncio?

### Performance Benefits

We use **asyncio** and **async/await** in this project for several important reasons:

1. **Non-Blocking I/O Operations**
   - Database operations (SQLite) are I/O-bound tasks that can block the event loop
   - With async/await, the server can handle multiple requests concurrently without blocking
   - While one request waits for database I/O, other requests can be processed

2. **Concurrency Without Threading**
   - Traditional synchronous code would require threads to handle multiple requests
   - Async/await provides concurrency without the overhead and complexity of thread management
   - Single-threaded event loop is more efficient for I/O-bound operations

3. **Scalability**
   - Async servers can handle many more concurrent connections than synchronous servers
   - Better resource utilization - CPU isn't wasted waiting for I/O operations
   - Ideal for MCP servers that may receive multiple tool calls simultaneously

4. **FastMCP Framework Support**
   - FastMCP is built on async principles and expects async tool functions
   - Using async ensures compatibility with FastMCP's internal architecture
   - Enables proper integration with MCP protocol's async nature

### Example: Synchronous vs Asynchronous

**Synchronous (Blocking):**
```python
def add_expense(...):
    conn = sqlite3.connect(DB_PATH)  # Blocks until connection established
    cursor.execute(...)              # Blocks until query completes
    conn.commit()                    # Blocks until commit finishes
    return result
```

**Asynchronous (Non-Blocking):**
```python
async def add_expense(...):
    async with aiosqlite.connect(DB_PATH) as conn:  # Non-blocking
        await conn.execute(...)                    # Yields control while waiting
        await conn.commit()                         # Other tasks can run
    return result
```

### When to Use Async

- ✅ **Use async for**: Database operations, API calls, file I/O, network requests
- ❌ **Don't use async for**: CPU-intensive computations (use multiprocessing instead)

## Running the Server

### Local MCP Server (stdio)

For local development and testing with Claude Desktop:

```bash
# Run the server (stdio transport - default)
uv run python main.py
```

This runs the server using **stdio** transport, which communicates via standard input/output. 
This is the standard way MCP servers communicate with clients like Claude Desktop.

### Remote MCP Server (HTTP)

For remote access and testing:

```bash
# Run the remote server on HTTP
uv run python main.py
```

The server is configured to run on:
- **Host**: `localhost`
- **Port**: `8080`
- **Transport**: `http`

Access the server at: `http://localhost:8080`

**Note**: Currently, the code is configured for HTTP transport. To switch to stdio (local), uncomment the stdio section and comment out the HTTP section in `main.py`.

## Local vs Remote Server

### Local Server (stdio)

**Characteristics:**
- Uses **stdio** (standard input/output) for communication
- Direct process communication - no network layer
- Lower latency - no HTTP overhead
- Used by Claude Desktop and other MCP clients
- Process-based: client spawns server process

**Use Cases:**
- Development and testing
- Integration with Claude Desktop
- Local tool execution
- Single-user scenarios

**Configuration:**
```python
if __name__ == "__main__":
    mcp.run()  # Defaults to stdio transport
```

### Remote Server (HTTP)

**Characteristics:**
- Uses **HTTP** protocol for communication
- Network-based communication
- Can be accessed from multiple clients
- Requires network configuration (host, port)
- Stateless HTTP requests

**Use Cases:**
- Production deployments
- Multiple clients accessing the same server
- Network-based integrations
- Cloud deployments
- API-like access patterns

**Configuration:**
```python
if __name__ == "__main__":
    mcp.run(transport="http", host="localhost", port=8080)
```

**Advantages:**
- Can serve multiple clients simultaneously
- Standard HTTP protocol (easier to debug)
- Can be deployed as a web service
- Better for distributed systems

**Disadvantages:**
- Network latency overhead
- Requires network configuration
- More complex deployment (firewall, ports, etc.)

## MCP Inspector

The MCP Inspector is a development tool that helps you test and debug your MCP server:

```bash
# Run the MCP inspector
uv run fastmcp dev main.py
```

**What it does:**
- Provides a web-based interface to test your MCP server
- Shows available tools, resources, and prompts
- Allows you to call tools and see responses
- Helps debug protocol issues
- Useful for development and testing

**Access:** Usually opens in your browser at `http://localhost:8000` or similar

## Error Handling

### Try/Except Blocks

All database operations are wrapped in try/except blocks for robust error handling:

```python
try:
    async with aiosqlite.connect(DB_PATH) as conn:
        # Database operations
        ...
except aiosqlite.Error as e:
    # Handle database-specific errors
    return {"status": "ERROR", "message": f"Database error: {str(e)}"}
except Exception as e:
    # Handle unexpected errors
    return {"status": "ERROR", "message": f"Unexpected error: {str(e)}"}
```

### Error Types

1. **`aiosqlite.Error`**: Database-specific errors (connection issues, SQL syntax errors, constraint violations)
2. **`Exception`**: Catch-all for unexpected errors (network issues, memory errors, etc.)

### Error Response Format

All errors return a consistent format:
```python
{
    "status": "ERROR",
    "message": "Error description here"
}
```

## Database Operations

### Async Database Access

We use **aiosqlite** instead of standard **sqlite3** for async database operations:

**Why aiosqlite?**
- Provides async/await support for SQLite
- Non-blocking database operations
- Compatible with asyncio event loop
- Same API as sqlite3 but async

### Database Initialization

The database is initialized at startup using `asyncio.run()`:

```python
async def init_db():
    try:
        async with aiosqlite.connect(DB_PATH) as conn:
            await conn.execute("CREATE TABLE IF NOT EXISTS ...")
            await conn.commit()
    except aiosqlite.Error as e:
        print(f"Error initializing database: {e}")
        raise

# Run at startup
asyncio.run(init_db())
```

**Why at startup?**
- Ensures database schema exists before handling requests
- Catches database issues early
- Sets up tables if they don't exist

### Connection Management

- **Context Managers**: `async with aiosqlite.connect()` ensures proper connection cleanup
- **Automatic Commits**: Explicit `await conn.commit()` after write operations
- **Row Factory**: Using `aiosqlite.Row` for easier data access

## FastMCP Account & Deployment

To deploy your MCP server:

1. **Create an account** at [FastMCP](https://fastmcp.com) (or similar platform)
2. **Upload your local MCP server** configuration
3. **Configure** the server settings (transport, host, port)
4. **Deploy** and get the server URL
5. **Update** client configurations to use the remote server

## Additional Information

### Project Structure

```
fastmcp-demo-server/
├── main.py              # Main server file with async tools
├── pyproject.toml       # Dependencies (includes aiosqlite)
├── expenses.db          # SQLite database (created automatically)
├── local-guide.md       # This file
├── README.md            # Project documentation
└── .gitignore           # Git ignore rules
```

### Dependencies

- **fastmcp**: MCP framework for building servers
- **aiosqlite**: Async SQLite database driver
- **asyncio**: Python's async/await framework (built-in)

### Best Practices

1. **Always use async/await** for I/O operations (database, network, files)
2. **Wrap database operations** in try/except blocks
3. **Use context managers** (`async with`) for resource cleanup
4. **Return consistent error formats** for better client handling
5. **Test locally** with stdio before deploying remotely
6. **Use MCP Inspector** for debugging during development

### Troubleshooting

**Issue**: Database locked errors
- **Solution**: Ensure all connections are properly closed (use context managers)

**Issue**: Async function not awaited
- **Solution**: Make sure to use `await` when calling async functions

**Issue**: Server not responding
- **Solution**: Check if the correct transport is configured (stdio vs http)

**Issue**: Import errors for aiosqlite
- **Solution**: Run `uv sync` to install dependencies

## Quick Reference

```bash
# Install dependencies
uv sync

# Run local server (stdio)
uv run python main.py

# Run with inspector (development)
uv run fastmcp dev main.py

# Run remote server (HTTP) - currently configured
uv run python main.py  # Runs on http://localhost:8080
```
