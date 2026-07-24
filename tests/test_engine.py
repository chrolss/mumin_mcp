"""Tests for the make_engine function."""

import os
from unittest.mock import patch

from mumin_mcp.engine import make_engine


def test_make_engine_uses_analytics_env_var():
    """make_engine(db_name='analytics') reads DB_ANALTICS."""
    with patch.dict(os.environ, {"DB_ANALTICS": "postgresql://user:pass@host:5432/analytics", "DB_LOVABLE": ""}):
        # Reload settings to pick up new env vars
        from mumin_mcp.config import Settings as S
        s = S.__new__(S)
        s.db_url = os.getenv("DB_URL", "")
        s.db_user = os.getenv("DB_USER")
        s.db_password = os.getenv("DB_PASSWORD")
        s.db_host = os.getenv("DB_HOST", "localhost")
        s.db_port = os.getenv("DB_PORT", "5432")
        s.db_name = os.getenv("DB_NAME", "analytics")
        s.debug = os.getenv("DEBUG", "false").lower() == "true"
        s.db_analytics_url = os.getenv("DB_ANALYTICS", os.getenv("DB_URL", ""))
        s.db_lovable_url = os.getenv("DB_LOVABLE", "")
        from mumin_mcp.engine import make_engine
        engine, _ = make_engine(db_name="analytics")
        assert "analytics" in engine.url
        assert "user" in engine.url


def test_make_engine_uses_lovable_env_var():
    """make_engine(db_name='lovable') reads DB_LOVABLE."""
    with patch.dict(os.environ, {"DB_LOVABLE": "postgresql://user:pass@host:5432/lovable", "DB_ANALYTICS": ""}):
        # Reload settings to pick up new env vars
        from mumin_mcp.config import Settings as S
        s = S.__new__(S)
        s.db_url = os.getenv("DB_URL", "")
        s.db_user = os.getenv("DB_USER")
        s.db_password = os.getenv("DB_PASSWORD")
        s.db_host = os.getenv("DB_HOST", "localhost")
        s.db_port = os.getenv("DB_PORT", "5432")
        s.db_name = os.getenv("DB_NAME", "analytics")
        s.debug = os.getenv("DEBUG", "false").lower() == "true"
        s.db_analytics_url = os.getenv("DB_ANALYTICS", os.getenv("DB_URL", ""))
        s.db_lovable_url = os.getenv("DB_LOVABLE", "")
        from mumin_mcp.engine import make_engine
        engine, _ = make_engine(db_name="lovable")
        assert "lovable" in engine.url
        assert "user" in engine.url


def test_make_engine_defaults_to_analytics():
    """make_engine() without a DB_URL falls back to settings.db_url."""
    with patch.dict(os.environ, {"DB_USER": "admin", "DB_PASSWORD": "[REDACTED]", "DB_HOST": "dbhost", "DB_PORT": "5432", "DB_NAME": "analytics", "DB_ANALYTICS": "", "DB_LOVABLE": ""}):
        # Reload settings to pick up new env vars
        from mumin_mcp.config import Settings as S
        s = S.__new__(S)
        s.db_url = os.getenv("DB_URL", "")
        s.db_user = os.getenv("DB_USER")
        s.db_password = os.getenv("DB_PASSWORD")
        s.db_host = os.getenv("DB_HOST", "localhost")
        s.db_port = os.getenv("DB_PORT", "5432")
        s.db_name = os.getenv("DB_NAME", "analytics")
        s.debug = os.getenv("DEBUG", "false").lower() == "true"
        s.db_analytics_url = os.getenv("DB_ANALYTICS", os.getenv("DB_URL", ""))
        s.db_lovable_url = os.getenv("DB_LOVABLE", "")
        from mumin_mcp.engine import make_engine
        engine, _ = make_engine()
        assert "analytics" in engine.url


def test_make_engine_both_dbs_are_different():
    """Both databases produce distinct engines."""
    with patch.dict(os.environ, {
        "DB_ANALYTICS": "postgresql://user:pass@host:5432/analytics",
        "DB_LOVABLE": "postgresql://user2:pass2@host2:5432/lovable",
    }):
        engine1, _ = make_engine(db_name="analytics")
        engine2, _ = make_engine(db_name="lovable")
        assert engine1 != engine2
