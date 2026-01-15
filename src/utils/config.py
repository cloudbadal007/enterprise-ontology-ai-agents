"""Configuration management for the application."""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""

    # API Keys
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY")

    # Database Configuration
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "postgresql://admin:password@localhost:5432/enterprise"
    )

    # Ontology Endpoint
    ONTOLOGY_ENDPOINT: str = os.getenv(
        "ONTOLOGY_ENDPOINT", "http://localhost:9999/blazegraph/sparql"
    )

    # MCP Server Configuration
    MCP_SERVER_PORT: int = int(os.getenv("MCP_SERVER_PORT", "8000"))
    MCP_SERVER_HOST: str = os.getenv("MCP_SERVER_HOST", "0.0.0.0")

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # File Paths
    ONTOLOGY_DIR: str = os.getenv("ONTOLOGY_DIR", "ontologies")
    DATA_DIR: str = os.getenv("DATA_DIR", "data")

    @classmethod
    def validate(cls) -> bool:
        """Validate that required configuration is present."""
        required = [
            cls.DATABASE_URL,
            cls.ONTOLOGY_ENDPOINT,
        ]
        return all(required)

    @classmethod
    def get_ontology_path(cls, filename: str) -> str:
        """Get full path to an ontology file."""
        return os.path.join(cls.ONTOLOGY_DIR, filename)


# Global config instance
config = Config()
