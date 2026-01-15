"""Pytest configuration and shared fixtures."""

import pytest
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


@pytest.fixture(scope="session")
def test_data_dir():
    """Return path to test data directory."""
    return os.path.join(os.path.dirname(__file__), "data")


@pytest.fixture(autouse=True)
def reset_config():
    """Reset config before each test."""
    # This ensures tests don't interfere with each other
    yield
    # Cleanup if needed
