"""Tests for agent_utils.bedrock module."""

import sys
from unittest.mock import patch

import pytest


@pytest.fixture(autouse=True)
def reset_env_checked():
    """Reset the env module's _checked flag before each test."""
    import agent_utils.env
    agent_utils.env._checked = False
    yield
    agent_utils.env._checked = False


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch, tmp_path):
    """Remove Bedrock env vars and chdir to empty tmp directory."""
    monkeypatch.delenv("ANTHROPIC_BEDROCK_PROFILE_NAME", raising=False)
    monkeypatch.delenv("ANTHROPIC_BEDROCK_REGION_NAME", raising=False)
    monkeypatch.chdir(tmp_path)


@pytest.fixture
def clear_bedrock_cache():
    """Clear get_bedrock_settings cache before each test that needs it."""
    import agent_utils.bedrock.loader
    agent_utils.bedrock.loader.get_bedrock_settings.cache_clear()
    yield
    agent_utils.bedrock.loader.get_bedrock_settings.cache_clear()


def test_settings_from_env(monkeypatch, clear_bedrock_cache):
    """Test that get_bedrock_settings reads from environment variables."""
    monkeypatch.setenv("ANTHROPIC_BEDROCK_PROFILE_NAME", "my-aws-profile")
    monkeypatch.setenv("ANTHROPIC_BEDROCK_REGION_NAME", "us-east-1")

    import agent_utils.bedrock.loader
    profile, region = agent_utils.bedrock.loader.get_bedrock_settings()

    assert profile == "my-aws-profile"
    assert region == "us-east-1"


def test_missing_settings_raise(clear_bedrock_cache):
    """Test that missing both env vars raises RuntimeError with both names."""
    import agent_utils.bedrock.loader

    with pytest.raises(RuntimeError) as exc_info:
        agent_utils.bedrock.loader.get_bedrock_settings()

    error_msg = str(exc_info.value)
    assert "ANTHROPIC_BEDROCK_PROFILE_NAME" in error_msg
    assert "ANTHROPIC_BEDROCK_REGION_NAME" in error_msg


def test_blank_settings_raise(monkeypatch, clear_bedrock_cache):
    """Test that blank profile name raises RuntimeError."""
    monkeypatch.setenv("ANTHROPIC_BEDROCK_PROFILE_NAME", "   ")
    monkeypatch.setenv("ANTHROPIC_BEDROCK_REGION_NAME", "us-east-1")

    import agent_utils.bedrock.loader

    with pytest.raises(RuntimeError) as exc_info:
        agent_utils.bedrock.loader.get_bedrock_settings()

    error_msg = str(exc_info.value)
    assert "ANTHROPIC_BEDROCK_PROFILE_NAME" in error_msg


def test_public_api_exported():
    """Test that all expected names are exported from agent_utils.bedrock."""
    import agent_utils.bedrock

    expected_names = [
        "get_bedrock_settings",
        "get_session",
        "get_bedrock_client",
        "get_llm",
        "get_llm_judge",
        "get_bedrock_chat_model",
        "get_claude_chat_agent",
        "get_claude_judge_agent",
        "get_bedrock_embedding",
        "load_env",
        "model_claude_haiku_id",
        "model_claude_sonnet_id",
    ]

    for name in expected_names:
        assert hasattr(agent_utils.bedrock, name), f"Missing export: {name}"


def test_model_ids():
    """Test that model IDs match the global constraints."""
    import agent_utils.bedrock

    assert agent_utils.bedrock.model_claude_haiku_id == "us.anthropic.claude-haiku-5-5"
    assert agent_utils.bedrock.model_claude_sonnet_id == "us.anthropic.claude-sonnet-5-5"


def test_getattr_unknown():
    """Test that accessing unknown attribute raises AttributeError."""
    import agent_utils.bedrock.loader

    with pytest.raises(AttributeError) as exc_info:
        _ = agent_utils.bedrock.loader.nope

    assert "nope" in str(exc_info.value)


def test_missing_extra_message(monkeypatch):
    """Test that missing boto3 raises ImportError with helpful message."""
    # Remove agent_utils.bedrock* modules if already loaded
    bedrock_modules = [k for k in sys.modules if k.startswith("agent_utils.bedrock")]
    removed_modules = {}
    for mod in bedrock_modules:
        removed_modules[mod] = sys.modules.pop(mod, None)

    # Mock boto3 as None to simulate missing dependency
    monkeypatch.setitem(sys.modules, "boto3", None)

    try:
        with pytest.raises(ImportError) as exc_info:
            import agent_utils.bedrock

        error_msg = str(exc_info.value)
        assert "agent-utils[bedrock]" in error_msg
    finally:
        # Restore sys.modules
        sys.modules.pop("boto3", None)
        for mod, val in removed_modules.items():
            if val is not None:
                sys.modules[mod] = val
