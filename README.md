# Mumin MCP Server

A Python-based MCP (Model Context Protocol) server built with FastMCP that exposes PostgreSQL database tools to AI agents.

## Features

- **PostgreSQL Database Access**: Expose database operations as MCP tools
- **SQLAlchemy Integration**: Use SQLAlchemy as the database driver
- **Secure Configuration**: Store secrets in `.env` file
- **Streamable HTTP Transport**: Modern MCP transport mode
- **Agent-Friendly**: Tools designed for AI agent consumption

## Project Structure

```
mumin_mcp/
├── src/
│   └── mumin_mcp/
│       ├── __init__.py          # Package exports
│       ├── config.py            # Environment & settings management
│       ├── engine.py            # SQLAlchemy engine factory
│       └── server.py            # FastMCP server with tools
├── tests/
│   ├── test_config.py           # Configuration tests
│   ├── test_engine.py           # Engine tests
│   └── test_server.py           # Server tests
├── run.py                       # CLI entrypoint
├── pyproject.toml               # Project configuration & dependencies
├── .env.example                 # Example environment variables
├── .env                         # Your secrets (gitignored)
└── README.md                    # This file
```

## Quick Start

### 1. Setup

```bash
# Clone or navigate to the project
cd mumin_mcp

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .
```

### 2. Configure

Copy `.env.example` to `.env` and fill in your database credentials:

```bash
cp .env.example .env
```

Edit `.env` with your PostgreSQL connection details:

```env
DB_URL=postgresql+psycopg2://user:password@localhost:5432/analytics
# Or use individual components:
DB_USER=your_username
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=analytics
```

### 3. Run the Server

```bash
python run.py
```

The server will start on the default streamable-http port and expose these tools:

- **`get_db_url`** - Return the current database connection URL
- **`create_db_session`** - Create a new database session
- **`execute_sql`** - Execute raw SQL queries

## Tools

### `get_db_url()`
Returns the current database connection URL.

### `create_db_session()`
Creates a new database session for direct use.

Returns:
```json
{
  "engine": "postgresql://...",
  "session": "<Session object>"
}
```

### `execute_sql(sql, params)`
Execute raw SQL queries against the database.

Arguments:
- `sql` (string): SQL query to execute
- `params` (list, optional): Query parameters

Returns formatted results with column names and data.

## Configuration

All settings are loaded from environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `DB_URL` | Full connection string | Empty (build from components) |
| `DB_USER` | Database username | - |
| `DB_PASSWORD` | Database password | - |
| `DB_HOST` | Database host | `localhost` |
| `DB_PORT` | Database port | `5432` |
| `DB_NAME` | Database name | `analytics` |
| `DEBUG` | Debug mode flag | `false` |

## Testing

```bash
pytest tests/ -v
```

## License

MIT
