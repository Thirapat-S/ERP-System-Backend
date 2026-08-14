import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.utils.security import Security
from app.database import Base, get_db
from contextlib import asynccontextmanager

# tables already exist in the dev DB - replacing the lifespan (create_all)
# with a no-op avoids a slow ~9s schema check on every TestClient startup
@asynccontextmanager
async def _noop_lifespan(app):
    yield

app.router.lifespan_context = _noop_lifespan
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()

engine = create_engine(os.getenv("DATABASE_URL"))

TestingSessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)

security = Security()


@pytest.fixture
def db():
    connection = engine.connect()
    transaction = connection.begin()

    session = TestingSessionLocal(bind=connection)

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()

@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()

@pytest.fixture
def user_payload():
    return {
        "username": "test-user",
        "full_name": "test user",
        "role_id": "2ed2be93-03ee-480e-a0c9-3df496aaf43e",  # uuid for test_user role
        "password_plaintext": "testuser01"
    }   