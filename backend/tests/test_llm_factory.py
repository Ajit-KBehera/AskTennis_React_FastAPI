"""
Unit tests for LLMFactory and Config (Gemini API).
"""
import pytest
from app.core.config.config import Config
from app.infrastructure.llm.llm_setup import LLMFactory


class TestLLMFactoryAndConfig:
    def test_config_gemini_provider(self, monkeypatch):
        """Test Config initialization and validation with GOOGLE_API_KEY."""
        monkeypatch.setenv("GOOGLE_API_KEY", "fake-test-key")
        monkeypatch.setenv("DEFAULT_MODEL", "gemini-2.5-flash")

        config = Config()
        assert config.model_name == "gemini-2.5-flash"
        assert config.api_key == "fake-test-key"
        assert config.validate_config() is True

    def test_config_missing_api_key_raises(self, monkeypatch):
        """Test Config raises ValueError when GOOGLE_API_KEY is missing."""
        monkeypatch.delenv("GOOGLE_API_KEY", raising=False)

        with pytest.raises(ValueError, match="Google API key not found"):
            Config()

    def test_create_llm_gemini(self):
        """Test LLMFactory creates ChatGoogleGenerativeAI for Gemini."""
        llm = LLMFactory.create_llm(
            api_key="fake-test-key",
            model="gemini-2.5-flash",
            temperature=0.0,
        )
        assert llm is not None
        assert getattr(llm, "model", None) == "gemini-2.5-flash"
        assert hasattr(llm, "bind_tools")
