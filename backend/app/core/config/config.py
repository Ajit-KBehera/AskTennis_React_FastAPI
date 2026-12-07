"""
Unified configuration management for AskTennis AI application.
Consolidates all configuration logic into a single class.
"""

import os
from app.core.constants import (
    DEFAULT_MODEL,
    DEFAULT_TEMPERATURE,
)

# Load environment variables from .env file (for local development)
try:
    from dotenv import load_dotenv

    load_dotenv()  # Load .env file if it exists
except ImportError:
    # python-dotenv not installed, environment variables must be set manually
    pass

from app.infrastructure.database.database_factory import DatabaseFactory
from app.infrastructure.database.base import DatabaseConfig


class Config:
    """
    Unified configuration class for the AskTennis AI application.
    Handles Gemini LLM configuration, API key, and database configuration.
    Supports local SQLite (development) and GCP Cloud SQL (production).
    """

    def __init__(self):
        """Initialize with default configuration."""
        self.environment = os.getenv("ENVIRONMENT", "development").strip().lower()

        # Gemini LLM configuration
        self.model_name = os.getenv("DEFAULT_MODEL", DEFAULT_MODEL)
        self.temperature = DEFAULT_TEMPERATURE
        self.api_key = self._get_api_key()

        # Database configuration - use factory to create appropriate config
        self.db_config: DatabaseConfig = DatabaseFactory.create_config()

    def _get_api_key(self) -> str:
        """
        Get Google Gemini API key from environment variables.
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key and api_key.strip():
            return api_key.strip()

        error_msg = (
            "❌ Google API key not found!\n\n"
            "Ensure GOOGLE_API_KEY is set as an environment variable.\n"
            "For local development, add GOOGLE_API_KEY=your_key_here to backend/.env."
        )
        raise ValueError(error_msg)

    def validate_config(self) -> bool:
        """Validate that all required configuration is present."""
        agent_valid = self.api_key is not None and self.api_key.strip() != ""
        database_valid = self.db_config.validate()
        return agent_valid and database_valid
