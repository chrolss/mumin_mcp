# Mumin MCP Server

Python FastMCP server exposing PostgreSQL database tools to AI agents.

## Quick commands

```bash
pip install -e .        # Install the package in editable mode
pytest tests/ -v         # Run tests
ruff check .             # Lint
python run.py            # Start the MCP server
```

## Project layout

```
src/mumin_mcp/          # Package: config, engine, server modules
tests/                  # pytest test modules (test_*.py)
run.py                  # CLI entrypoint
pyproject.toml          # Dependencies, pytest, and ruff config
.env                    # Secrets — never commit
```

## Conventions

- **Source**: `src/mumin_mcp/` — one module per concern (`config.py`, `engine.py`, `server.py`).
- **Tools**: Decorate with `@mcp.tool()` from FastMCP; use `text()` for raw SQL.
- **Testing**: `pytest` with mocks when a live DB is unavailable (`@patch` from `unittest.mock`).
- **Config**: All settings loaded from environment variables via `python-dotenv`.
- **Python 3.12+** required.

## Avoid

- Never commit `.env` or secrets.
- Don't add files to `__pycache__` or `.runs/` — they are gitignored.
- Don't modify vendored packages or `venv/`.
- Don't change `pyproject.toml` unless adding a dependency or changing tool config.
