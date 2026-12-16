
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app, get_db
from database import Base
import models


# Separate temporary database for testing
SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


@pytest.fixture
def client():

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


# Create an Admin account and return its JWT token
@pytest.fixture
def admin_token(client):

    email = "admin_test@example.com"
    password = "Test12345"

    client.post(
        "/register",
        json={"email": email, "password": password}
    )

    db = TestingSessionLocal()

    user = db.query(models.User).filter(
        models.User.email == email
    ).first()

    user.role = "admin"
    db.commit()
    db.close()

    response = client.post(
        "/login",
        data={"username": email, "password": password}
    )

    return response.json()["access_token"]


# Create a Student account and return its JWT token
@pytest.fixture
def student_token(client):

    email = "student_test@example.com"
    password = "Test12345"

    client.post(
        "/register",
        json={"email": email, "password": password}
    )

    response = client.post(
        "/login",
        data={"username": email, "password": password}
    )

    return response.json()["access_token"]
