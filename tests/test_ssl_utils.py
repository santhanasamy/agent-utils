"""Tests for SSL trust store initialization."""

import pytest


def test_import_initializes():
    """Importing agent_utils should auto-initialize the trust store."""
    import agent_utils
    assert agent_utils.is_trust_store_initialized()


def test_second_call_is_noop():
    """Second call to init_trust_store should return False (already initialized)."""
    import agent_utils
    assert agent_utils.init_trust_store() is False


def test_force_reinjects(monkeypatch):
    """force=True should re-inject even if already initialized."""
    import agent_utils
    import agent_utils.ssl_utils

    call_count = 0
    original_inject = agent_utils.ssl_utils.truststore.inject_into_ssl

    def counting_inject():
        nonlocal call_count
        call_count += 1
        return original_inject()

    monkeypatch.setattr(
        agent_utils.ssl_utils.truststore,
        "inject_into_ssl",
        counting_inject
    )

    # Reset to known state and verify force re-injection
    call_count = 0
    result = agent_utils.init_trust_store(force=True)
    assert result is True
    assert call_count == 1


def test_version():
    """Package should have __version__ = '0.1.0'."""
    import agent_utils
    assert agent_utils.__version__ == "0.1.0"
