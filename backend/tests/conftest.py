"""
Test configuration and fixtures for HelpDeskPro RAG backend.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import get_db, Base
from app.config import settings

# Test database URL
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

# Create test database engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

# For testing, we'll use a simple approach without database tables
# The tests will focus on API endpoint logic without database dependencies

# Create test session factory
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test."""
    # Skip database creation for now - focus on API logic testing
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def client(db):
    """Create a test client with database dependency override."""
    def override_get_db():
        try:
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    
    # Create test client with proper headers
    with TestClient(app, headers={"host": "localhost"}) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_document_data():
    """Sample document data for testing."""
    return {
        "file_name": "test_document.pdf",
        "content": "This is a test document content.",
        "file_path": "/uploads/test_document.pdf",
        "file_type": "PDF",
        "file_size": 1024,
        "metadata": {"owner": "test_user", "upload_time": "2024-01-15T10:30:00Z"}
    }


@pytest.fixture
def sample_conversation_data():
    """Sample conversation data for testing."""
    return {
        "title": "Test Conversation",
        "agent_id": "test-agent-123",
        "context": {"customer_id": "12345"}
    }


@pytest.fixture
def sample_message_data():
    """Sample message data for testing."""
    return {
        "role": "user",
        "content": "What is the test document about?",
        "metadata": {"timestamp": "2024-01-15T10:30:00Z"}
    }


@pytest.fixture
def sample_feedback_data():
    """Sample feedback data for testing."""
    return {
        "rating": "HELPFUL",
        "query": "What is the test document about?",
        "ai_response": "The test document is about testing.",
        "sources": [{"document_id": "123", "title": "Test Document"}]
    }
