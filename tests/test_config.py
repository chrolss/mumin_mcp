"""Tests for the config module."""

import os
from unittest.mock import patch

from mumin_mcp.config import Settings


def test_settings_loads_db_url_from_env():
    """settings.db_url is populated from DB_URL env var."""
    with patch.dict(os.environ, {"DB_URL": "postgresql://user:pass@host/analytics"}):
        assert Settings().db_url == "postgresql://user:pass@host/analytics"


def test_settings_falls_back_to_components():
    """settings.db_connection_string builds URL from components when DB_URL is empty."""
    with patch.dict(os.environ, {
        "DB_USER": "admin",
        "DB_PASSWORD": "[REDACTED]",
        "DB_HOST": "db.example.com",
        "DB_PORT": "5433",
        "DB_NAME": "mydb",
        "DB_URL": "",
        "DB_ANALYTICS": "",
        "DB_LOVABLE": "",
    }):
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
        s.db_connection_string = property(lambda self: self._build_connection_string())
        cs = s.db_connection_string
        assert "postgresql://admin:secret@db.example.com:5433/mydb" == cs


def test_settings_db_name_default():
    """DB_NAME defaults to analytics."""
    with patch.dict(os.environ, {}, clear=True):
        s = Settings()
        assert s.db_name == "analytics"
