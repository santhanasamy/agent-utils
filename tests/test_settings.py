"""Tests for agent_utils.settings module."""

import os
from pathlib import Path
import pytest


def test_reads_project_env(tmp_path, monkeypatch):
    """Settings should read .env from current working directory."""
    # Clear all API key env vars
    for key in [
        "OPENAI_API_KEY",
        "TAVILY_API_KEY",
        "VALYU_API_KEY",
        "ANTHROPIC_API_KEY",
        "GOOGLE_API_KEY",
        "LANGSMITH_API_KEY",
        "LANGSMITH_TRACING",
        "LANGSMITH_PROJECT",
    ]:
        monkeypatch.delenv(key, raising=False)

    # Create .env file in tmp directory
    env_file = tmp_path / ".env"
    env_file.write_text("VALYU_API_KEY=abc123\n")

    # Change to tmp directory
    monkeypatch.chdir(tmp_path)

    # Import after chdir and env setup
    from agent_utils.settings import Settings

    settings = Settings()
    assert settings.valyu_api_key is not None
    assert settings.valyu_api_key.get_secret_value() == "abc123"


def test_secret_masked(tmp_path, monkeypatch):
    """Secret values should be masked in repr and str."""
    # Clear all API key env vars
    for key in [
        "OPENAI_API_KEY",
        "TAVILY_API_KEY",
        "VALYU_API_KEY",
        "ANTHROPIC_API_KEY",
        "GOOGLE_API_KEY",
        "LANGSMITH_API_KEY",
        "LANGSMITH_TRACING",
        "LANGSMITH_PROJECT",
    ]:
        monkeypatch.delenv(key, raising=False)

    # Create .env file with secret
    env_file = tmp_path / ".env"
    env_file.write_text("VALYU_API_KEY=abc123\n")

    # Change to tmp directory
    monkeypatch.chdir(tmp_path)

    # Import after chdir and env setup
    from agent_utils.settings import Settings

    settings = Settings()

    # Secret should not appear in repr or str
    assert "abc123" not in repr(settings)
    assert "abc123" not in str(settings)


def test_no_env_ok(tmp_path, monkeypatch):
    """Settings should work with no .env file and no environment variables."""
    # Clear all API key env vars
    for key in [
        "OPENAI_API_KEY",
        "TAVILY_API_KEY",
        "VALYU_API_KEY",
        "ANTHROPIC_API_KEY",
        "GOOGLE_API_KEY",
        "LANGSMITH_API_KEY",
        "LANGSMITH_TRACING",
        "LANGSMITH_PROJECT",
    ]:
        monkeypatch.delenv(key, raising=False)

    # Empty directory, no .env
    monkeypatch.chdir(tmp_path)

    # Import after chdir and env setup
    from agent_utils.settings import Settings

    settings = Settings()
    assert settings.openai_api_key is None


def test_no_required_fields(tmp_path, monkeypatch):
    """Settings() should succeed with no environment at all."""
    # Clear all API key env vars
    for key in [
        "OPENAI_API_KEY",
        "TAVILY_API_KEY",
        "VALYU_API_KEY",
        "ANTHROPIC_API_KEY",
        "GOOGLE_API_KEY",
        "LANGSMITH_API_KEY",
        "LANGSMITH_TRACING",
        "LANGSMITH_PROJECT",
    ]:
        monkeypatch.delenv(key, raising=False)

    # Empty directory
    monkeypatch.chdir(tmp_path)

    # Import after chdir and env setup
    from agent_utils.settings import Settings

    # Should not raise
    settings = Settings()
    assert settings is not None
