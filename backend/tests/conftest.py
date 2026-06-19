"""Pytest fixtures: a TestClient backed by an isolated temp SQLite database."""
from __future__ import annotations

import os
import tempfile
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture()
def client() -> Iterator[TestClient]:
    """Yield a TestClient wired to a fresh temporary SQLite database."""
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(db_fd)
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

    # Import after setting DATABASE_URL so the engine binds to the temp DB.
    from app import database, main

    test_engine = create_engine(
        os.environ["DATABASE_URL"], connect_args={"check_same_thread": False}
    )
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    # Point the app's engine/session at the temp database.
    database.engine = test_engine
    database.SessionLocal = TestSession
    main.engine = test_engine
    database.Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    main.app.dependency_overrides[database.get_db] = override_get_db

    with TestClient(main.app) as c:
        yield c

    main.app.dependency_overrides.clear()
    os.remove(db_path)
