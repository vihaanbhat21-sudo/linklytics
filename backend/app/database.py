"""Database configuration and session management.

Uses SQLite via SQLAlchemy. The database file lives next to the backend
package so the app runs out of the box with no external services.
"""
from __future__ import annotations

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Allow overriding the database URL (used by tests with an in-memory DB).
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./linklytics.db")

# check_same_thread is required for SQLite when used with FastAPI's threadpool.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Declarative base class for all ORM models."""


def get_db():
    """FastAPI dependency that yields a database session and closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
