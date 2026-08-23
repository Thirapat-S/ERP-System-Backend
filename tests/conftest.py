import pytest
import os

os.environ["TESTING"] = "1"

import uuid
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db, Base
from app.utils.security import Security
from tests.helper_test import create_user_bypass, login
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env.local", override=True)

DATABASE_URL = os.getenv("DATABASE_URL")

security = Security()

engine = create_engine(DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=engine)

@asynccontextmanager
async def _noop_life_span(app):
    yield

app.router.lifespan_context = _noop_life_span

@pytest.fixture(scope="session", autouse=True)
def setup_database():
    print("DATABASE:", DATABASE_URL)
    print("TABLES:", list(Base.metadata.tables.keys()))
    Base.metadata.create_all(bind=engine)
    yield

@pytest.fixture(scope="function")
def db():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    if transaction.is_active:
        transaction.rollback()
    connection.close()

@pytest.fixture(scope="function")
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def auth_client(client, db):
    def _auth(ref_role: str = "user"):
        user = create_user_bypass(db, ref_role=ref_role)
        login(client, username=user.username)
        return user
    return _auth