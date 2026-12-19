import os
from typing import Iterator

# Provide default DB settings before importing user_backend so pydantic-settings initializes cleanly
os.environ.setdefault("DB_ADDR", "localhost")
os.environ.setdefault("DB_USER", "test")
os.environ.setdefault("DB_PASSWORD", "test")
os.environ.setdefault("DB_NAME", "test_db")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import user_backend.db.session as db_session
from user_backend.__main__ import app
from user_backend.models.base import Base


@pytest.fixture(autouse=True)
def isolated_sqlite_db(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Use an isolated in-memory SQLite database for every test."""
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    test_session_maker = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    monkeypatch.setattr(db_session, "engine", test_engine)
    monkeypatch.setattr(db_session, "_session", test_session_maker)

    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)
