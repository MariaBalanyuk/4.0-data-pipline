
from functools import lru_cache

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from app.config import get_settings
from app.core.exceptions import DatabaseError


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Create and cache the PostgreSQL engine."""

    settings = get_settings()

    return create_engine(
        settings.database_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
        pool_recycle=1800,
        echo=False,
    )


def check_database_connection() -> None:
    """Check whether PostgreSQL is reachable."""

    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))

    except SQLAlchemyError as exc:
        raise DatabaseError(
            "Could not connect to PostgreSQL"
        ) from exc
