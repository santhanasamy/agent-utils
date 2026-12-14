"""Tests for agent_utils.web_search module."""

import os
from pathlib import Path


def test_search_calls_valyu(monkeypatch, tmp_path):
    """Test that web_search_using_valyu calls Valyu.search with the query."""
    # Chdir to empty tmp_path so load_project_env finds no .env
    original_cwd = Path.cwd()
    os.chdir(tmp_path)

    # Reset env module's _checked flag if it exists
    try:
        import agent_utils.env
        agent_utils.env._checked = False
    except (ImportError, AttributeError):
        pass

    # Create a fake Valyu class
    class FakeValyu:
        def search(self, q):
            return {"q": q}

    # Monkeypatch Valyu in the web_search module
    import agent_utils.web_search
    monkeypatch.setattr(agent_utils.web_search, "Valyu", FakeValyu)

    try:
        # Call the function
        result = agent_utils.web_search.web_search_using_valyu("hello")

        # Assert the result matches expected output
        assert result == {"q": "hello"}
    finally:
        # Restore original cwd
        os.chdir(original_cwd)
