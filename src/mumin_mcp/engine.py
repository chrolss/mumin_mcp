"""SQLAlchemy engine factory for Mumin MCP."""

import sqlalchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from .config import settings

import logging

logger = logging.getLogger(__name__)

def make_engine(db_name: str = "analytics") -> tuple:
    """Create and return a SQLAlchemy engine and session factory.

    Args:
        db_name: Database name. Use "analytics" or "lovable" to select
            the corresponding env var (DB_ANALTICS / DB_LOVABLE).

    Returns:
        Tuple of (engine, SessionLocal) where SessionLocal is bound to
        the engine for convenience.

    Example:
        >>> engine, SessionLocal = make_engine()
        >>> SessionLocal()
        <sqlalchemy.orm.session.Session object at ...>
    """
    if db_name == "analytics":
        db_url = settings.db_analytics_url
    elif db_name == "lovable":
        db_url = settings.db_lovable_url

    if db_url:
        engine = sqlalchemy.create_engine(db_url)
        logger.info(f"Created engine for {db_name} database")
    else:
        engine = sqlalchemy.create_engine(
            f"postgresql://{settings.db_user}:{settings.db_password}"
            f"@{settings.db_host}:{settings.db_port}/analytics"
        )
        logger.info(f"Created engine using fallback database")

    SessionLocal = sessionmaker(bind=engine)
    return engine, SessionLocal
