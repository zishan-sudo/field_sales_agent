"""Pytest configuration and fixtures."""

import pytest
import asyncio
import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Set test environment variables
os.environ["ENVIRONMENT"] = "testing"
os.environ["LOG_LEVEL"] = "DEBUG"


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_data_dir():
    """Get the test data directory."""
    return Path(__file__).parent / "data"


@pytest.fixture
def mock_openai_key():
    """Mock OpenAI API key for testing."""
    return "sk-test-key-for-testing"


@pytest.fixture(autouse=True)
def set_test_env(mock_openai_key):
    """Set test environment variables."""
    os.environ["OPENAI_API_KEY"] = mock_openai_key
    os.environ["CRM_DATABASE_URL"] = "sqlite:///./tests/data/test_crm.db"
    os.environ["ERP_DATABASE_URL"] = "sqlite:///./tests/data/test_erp.db"
