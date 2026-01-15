"""Tests for utility modules."""

import pytest
import os
from unittest.mock import patch
from src.utils.config import Config, config
from src.utils.logging import get_logger


class TestConfig:
    """Test cases for Config."""

    def test_config_attributes(self):
        """Test that config has required attributes."""
        assert hasattr(config, "DATABASE_URL")
        assert hasattr(config, "ONTOLOGY_ENDPOINT")
        assert hasattr(config, "MCP_SERVER_PORT")

    @patch.dict(os.environ, {
        "DATABASE_URL": "postgresql://test:test@localhost/test",
        "ONTOLOGY_ENDPOINT": "http://test:9999/sparql"
    })
    def test_config_from_env(self):
        """Test config loads from environment variables."""
        # Reload config
        from importlib import reload
        from src.utils import config as config_module
        reload(config_module)
        
        assert config_module.config.DATABASE_URL == "postgresql://test:test@localhost/test"
        assert config_module.config.ONTOLOGY_ENDPOINT == "http://test:9999/sparql"

    def test_config_defaults(self):
        """Test config has default values."""
        # Test that defaults are set if env vars not present
        assert config.DATABASE_URL is not None
        assert config.ONTOLOGY_ENDPOINT is not None

    def test_get_ontology_path(self):
        """Test get_ontology_path method."""
        path = Config.get_ontology_path("test.ttl")
        
        assert isinstance(path, str)
        assert "test.ttl" in path

    def test_validate(self):
        """Test config validation."""
        # Should return True if required fields are present
        result = Config.validate()
        assert isinstance(result, bool)


class TestLogging:
    """Test cases for logging utilities."""

    def test_get_logger(self):
        """Test get_logger function."""
        logger = get_logger("test_module")
        
        assert logger is not None
        assert logger.name == "test_module"

    def test_get_logger_default(self):
        """Test get_logger without name."""
        logger = get_logger()
        
        assert logger is not None

    def test_logger_levels(self):
        """Test logger has standard levels."""
        logger = get_logger("test")
        
        assert hasattr(logger, "debug")
        assert hasattr(logger, "info")
        assert hasattr(logger, "warning")
        assert hasattr(logger, "error")
