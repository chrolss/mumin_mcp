"""FastMCP server exposing PostgreSQL database tools."""

import os
import logging

from fastmcp import FastMCP

from .config import settings
from .engine import make_engine
from sqlalchemy import text
from typing import Any, List, Optional

logger = logging.getLogger(__name__)

def _filter_clause(
    column: str,
    values: Optional[List[str]],
    param_prefix: str,
) -> tuple[str, dict[str, Any]]:
    """Build IN (...) when values are provided, otherwise a tautology (no filter).

    An absent filter must not constrain the query: returning
    "column IS NOT NULL" would silently drop rows where the column is NULL
    (e.g. every income category has payment_method = NULL).
    """
    if values:
        placeholders = ", ".join(f":{param_prefix}_{i}" for i in range(len(values)))
        params = {f"{param_prefix}_{i}": value for i, value in enumerate(values)}
        return f"{column} IN ({placeholders})", params
    return "TRUE", {}


global mcp
mcp = FastMCP(
    name="mumin-mcp",
    instructions="MCP server that exposes PostgreSQL database tools. "
                    "Use these tools to interact with the mumin database.",
)

@mcp.tool()
def db_health_check() -> str:
    """Check the health of the database."""
    engine, SessionLocal = make_engine()
    session = SessionLocal()

    try:
        session.execute(text("SELECT 1;"))
    except Exception as e:
        return f"Error: {str(e)}"
    finally:
        session.close()
    return "Database is healthy"


@mcp.tool()
def create_db_session(db_name: str = "analytics") -> dict:
    """Create a new database session.

    Returns:
        Dictionary with 'engine' and 'session' keys for direct use.
    """
    engine, SessionLocal = make_engine(db_name)
    session = SessionLocal()
    return {
        "engine": str(engine.url),
        "session": session,
    }


@mcp.tool()
def get_finance_categories() -> List[dict[str, Any]] | List[str]:
    """Get the distinct finance categories from the database.

    Returns:
        List of distinct parent_category and category pairs.
    """
    engine, SessionLocal = make_engine("analytics")
    session = SessionLocal()

    category_query = """
    SELECT 
        DISTINCT parent_category, 
        category,
        type,
        payment_method
    FROM 
        home_finance 
    ORDER by parent_category;
    """
    try:
        result = session.execute(text(category_query))
        rows = result.fetchall()
        return [dict(row._mapping) for row in rows]
    except Exception as e:
        return [f"Error: {str(e)}"]
    finally:
        session.close()


@mcp.tool()
def get_finance_posts(
    category: Optional[List[str]] = None,
    parent_category: Optional[List[str]] = None,
    payment_method: Optional[List[str]] = None,
    year_month: Optional[List[str]] = None,
) -> List[dict[str, Any]] | List[str]:
    """Get the finance posts from the database.

    Args:
        category: A list of categories to filter by.
        parent_category: A list of parent categories to filter by.
        payment_method: Either "card", "transfer" or blank for both
        year_month: A list of year months to filter by. Format: YYYY-MM

    Returns:
        List of finance posts and all their attributes, including the budget
        amount (as "amount"), the actual amount and whether an actual has
        been entered ("actual_set").
    """
    engine, SessionLocal = make_engine("lovable")
    session = SessionLocal()

    conditions = []
    params: dict[str, Any] = {}
    for column, values, prefix in [
        ("c.name", category, "cat"),
        ("p.name", parent_category, "pcat"),
        ("b.year_month", year_month, "ym"),
        ("c.payment_method", payment_method, "pm"),
    ]:
        clause, clause_params = _filter_clause(column, values, prefix)
        conditions.append(clause)
        params.update(clause_params)

    # TODO: replace home_finance with below query (OLAP to OLTP)
    query = f"""
    select
        b.id,
        b.year_month,
        c.name AS category,
        p.name AS parent_category,
        c.type,
        c.payment_method,
        b.budget_amount AS amount,
        b.actual_amount,
        b.actual_set
    FROM budget_entries AS b
    inner join categories AS c
    on b.category_id = c.id
    inner join categories AS p
    on c.parent_id = p.id
    WHERE {" AND ".join(conditions)};
    """


    
    #query = f"""
    #SELECT *
    #FROM home_finance
    #WHERE {" AND ".join(conditions)}
    #ORDER BY parent_category;
    #"""

    try:
        result = session.execute(text(query), params)
        rows = result.fetchall()
        return [dict(row._mapping) for row in rows]
    except Exception as e:
        return [f"Error: {str(e)}"]
    finally:
        session.close()



#@mcp.tool()
#def execute_sql(sql: str, db_name: str = "analytics", params: Optional[List[str]] = None) -> str:
#    """Execute raw SQL query against the database.
#
#    Args:
#        sql: SQL query string to execute.
#        params: Optional list of parameters for the query.
#
#    Returns:
#        Formatted string with execution results.
#    """
#    engine, SessionLocal = make_engine(db_name)
#    session = SessionLocal()
#    try:
#        if params:
#            result = session.execute(text(sql), params)
#        else:
#            result = session.execute(text(sql))
#
#        if result.returns_rows:
#            rows = result.fetchall()
#            output = "Columns: " + str(result.keys()) + "\n"
#            for row in rows[:100]:  # Limit output to 100 rows
#                output += str(row) + "\n"
#            return output
#        else:
#            return f"Rows affected: {result.rowcount}"
#    except Exception as e:
#        return f"Error: {str(e)}"
#    finally:
#        session.close()


@mcp.tool()
def update_finance_post(year_month: str,
                        category: str,
                        amount: int,
                        ) -> str:
    """Update a finance post in the database.
    First it finds the category ID for the given category from db_lovable.
    Lastly it takes that category ID, year_month and amount and updates the finance post.

    Finds the post_id, The primary key in lovable_db.budget_entries, to be updated
    Args:
        year_month: The date to be updated
        category: The category to be updated
        
        amount: The amount of the finance post to update.

    Returns:
        A string indicating whether the finance post was updated successfully.
    """
    engine_lovable, SessionLocal_lovable = make_engine("lovable")
    session_lovable = SessionLocal_lovable()

    first_query = f"""
        select
            b.id
        FROM budget_entries AS b
        inner join categories AS c
        on b.category_id = c.id
        WHERE name = '{category}' AND year_month = '{year_month}';
    """

    try:
        result = session_lovable.execute(
            text(
                first_query
            )
        )
        logger.info(f"Result before commit {result}")

        budget_id = result.scalar()
    except Exception as e:
        session_lovable.rollback()
        session_lovable.close()
        return f"Error finding primary key: {str(e)}"

    if budget_id is not None:
        try:
            result = session_lovable.execute(
                text(
                    f"UPDATE budget_entries SET budget_amount = {amount} WHERE id = '{budget_id}'"
                )
            )
            logger.info(f"Result before commit {result}")
            session_lovable.commit()
            if result.returns_rows:
                rows = result.fetchall()
                logger.info(f"Result from postgres {rows}")
                session_lovable.close()
                return f"Finance post updated successfully. Post ID: {budget_id}"
        except Exception as e:
            session_lovable.rollback()
            session_lovable.close()
            return f"Error updating finance post: {str(e)}"
        finally:
            session_lovable.close()
            return "Done"
    else:
        return f"No results for {year_month} and {category}"

