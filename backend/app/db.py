import os

from sqlalchemy import create_engine


def get_database_url() -> str:
    return os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:postgres@db:5432/restaurant_analytics",
    )


engine = create_engine(get_database_url(), pool_pre_ping=True)
