"""Tests for agent_utils.env module."""

import os
import pathlib
import subprocess
import warnings
from unittest.mock import MagicMock

import pytest

import agent_utils.env


@pytest.fixture(autouse=True)
def reset_env_check_flag():
    """Reset the once-per-process flag before each test."""
    agent_utils.env._checked = False
    yield
    agent_utils.env._checked = False


@pytest.fixture
def clean_env(monkeypatch):
    """Remove test env vars."""
    monkeypatch.delenv("AGENT_UTILS_TEST_X", raising=False)
    monkeypatch.delenv("AGENT_UTILS_SKIP_ENV_CHECK", raising=False)


def test_loads_env_from_cwd(tmp_path, monkeypatch, clean_env):
    """Load .env from parent directory when called from subfolder."""
    # Create .env in tmp_path
    env_file = tmp_path / ".env"
    env_file.write_text("AGENT_UTILS_TEST_X=from-file\n")

    # Create subfolder and chdir into it
    subfolder = tmp_path / "subfolder"
    subfolder.mkdir()
    monkeypatch.chdir(subfolder)

    # Load env
    result = agent_utils.env.load_project_env()

    assert result == env_file
    assert os.environ["AGENT_UTILS_TEST_X"] == "from-file"


def test_shell_env_wins(tmp_path, monkeypatch, clean_env):
    """Shell environment variable takes precedence over .env file."""
    # Create .env
    env_file = tmp_path / ".env"
    env_file.write_text("AGENT_UTILS_TEST_X=from-file\n")

    # Set shell env
    monkeypatch.setenv("AGENT_UTILS_TEST_X", "from-shell")
    monkeypatch.chdir(tmp_path)

    # Load env
    agent_utils.env.load_project_env()

    # Shell value should win
    assert os.environ["AGENT_UTILS_TEST_X"] == "from-shell"


def test_no_env_file_returns_none(tmp_path, monkeypatch, clean_env, recwarn):
    """Return None when no .env file exists."""
    monkeypatch.chdir(tmp_path)

    result = agent_utils.env.load_project_env()

    assert result is None
    assert len(recwarn) == 0


def test_not_ignored_warns(tmp_path, monkeypatch, clean_env):
    """Warn when .env is not git-ignored."""
    # Initialize git repo
    subprocess.run(
        ["git", "init"],
        cwd=tmp_path,
        capture_output=True,
        check=True,
        env={**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    )
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=tmp_path,
        capture_output=True,
        check=True
    )
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=tmp_path,
        capture_output=True,
        check=True
    )

    # Create .env without .gitignore
    env_file = tmp_path / ".env"
    env_file.write_text("AGENT_UTILS_TEST_X=value\n")

    monkeypatch.chdir(tmp_path)

    # Should warn
    with pytest.warns(UserWarning, match=r"\.env is not git-ignored.*Add '\.env' to \.gitignore"):
        agent_utils.env.load_project_env()


def test_ignored_no_warning(tmp_path, monkeypatch, clean_env, recwarn):
    """No warning when .env is properly git-ignored."""
    # Initialize git repo
    subprocess.run(
        ["git", "init"],
        cwd=tmp_path,
        capture_output=True,
        check=True,
        env={**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    )
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=tmp_path,
        capture_output=True,
        check=True
    )
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=tmp_path,
        capture_output=True,
        check=True
    )

    # Create .gitignore with .env
    gitignore = tmp_path / ".gitignore"
    gitignore.write_text(".env\n")

    # Create .env
    env_file = tmp_path / ".env"
    env_file.write_text("AGENT_UTILS_TEST_X=value\n")

    monkeypatch.chdir(tmp_path)

    # Should not warn
    agent_utils.env.load_project_env()
    assert len(recwarn) == 0


def test_not_a_git_repo_no_warning(tmp_path, monkeypatch, clean_env, recwarn):
    """No warning when not in a git repository."""
    # Create .env without git init
    env_file = tmp_path / ".env"
    env_file.write_text("AGENT_UTILS_TEST_X=value\n")

    monkeypatch.chdir(tmp_path)

    # Should not warn
    agent_utils.env.load_project_env()
    assert len(recwarn) == 0


def test_git_missing_no_warning(tmp_path, monkeypatch, clean_env, recwarn):
    """No warning when git command is not available."""
    # Create .env
    env_file = tmp_path / ".env"
    env_file.write_text("AGENT_UTILS_TEST_X=value\n")

    monkeypatch.chdir(tmp_path)

    # Mock subprocess.run to raise FileNotFoundError
    original_run = agent_utils.env.subprocess.run

    def mock_run(*args, **kwargs):
        if args[0][0] == "git":
            raise FileNotFoundError("git not found")
        return original_run(*args, **kwargs)

    monkeypatch.setattr(agent_utils.env.subprocess, "run", mock_run)

    # Should not warn and should return True
    result = agent_utils.env.check_env_ignored(env_file)
    assert result is True
    assert len(recwarn) == 0


def test_skip_flag(tmp_path, monkeypatch, clean_env, recwarn):
    """Skip check when AGENT_UTILS_SKIP_ENV_CHECK=1 in shell."""
    # Initialize git repo
    subprocess.run(
        ["git", "init"],
        cwd=tmp_path,
        capture_output=True,
        check=True,
        env={**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    )
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=tmp_path,
        capture_output=True,
        check=True
    )
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=tmp_path,
        capture_output=True,
        check=True
    )

    # Create .env without .gitignore (would normally warn)
    env_file = tmp_path / ".env"
    env_file.write_text("AGENT_UTILS_TEST_X=value\n")

    # Set skip flag in shell
    monkeypatch.setenv("AGENT_UTILS_SKIP_ENV_CHECK", "1")
    monkeypatch.chdir(tmp_path)

    # Should not warn
    agent_utils.env.load_project_env()
    assert len(recwarn) == 0


def test_skip_flag_in_dotenv(tmp_path, monkeypatch, clean_env, recwarn):
    """Skip check when AGENT_UTILS_SKIP_ENV_CHECK is set only in .env file."""
    # Initialize git repo
    subprocess.run(
        ["git", "init"],
        cwd=tmp_path,
        capture_output=True,
        check=True,
        env={**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    )
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=tmp_path,
        capture_output=True,
        check=True
    )
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=tmp_path,
        capture_output=True,
        check=True
    )

    # Create .env without .gitignore, but with skip flag inside the file
    env_file = tmp_path / ".env"
    env_file.write_text("AGENT_UTILS_SKIP_ENV_CHECK=1\nAGENT_UTILS_TEST_X=value\n")

    # Do NOT set skip flag in shell - only in .env
    monkeypatch.chdir(tmp_path)

    # Should not warn because the flag is loaded from .env before the check
    agent_utils.env.load_project_env()
    assert len(recwarn) == 0


def test_skip_flag_truthy_values(tmp_path, monkeypatch, clean_env, recwarn):
    """Skip check accepts truthy values: 1, true, yes (case-insensitive)."""
    # Initialize git repo
    subprocess.run(
        ["git", "init"],
        cwd=tmp_path,
        capture_output=True,
        check=True,
        env={**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    )
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=tmp_path,
        capture_output=True,
        check=True
    )
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=tmp_path,
        capture_output=True,
        check=True
    )

    # Create .env without .gitignore (would normally warn)
    env_file = tmp_path / ".env"
    env_file.write_text("AGENT_UTILS_TEST_X=value\n")

    monkeypatch.chdir(tmp_path)

    # Test various truthy values
    for value in ["1", "true", "True", "TRUE", "yes", "Yes", "YES"]:
        agent_utils.env._checked = False  # Reset flag
        monkeypatch.setenv("AGENT_UTILS_SKIP_ENV_CHECK", value)
        agent_utils.env.load_project_env()
        assert len(recwarn) == 0, f"Expected no warning for AGENT_UTILS_SKIP_ENV_CHECK={value}"


def test_warning_emitted_once(tmp_path, monkeypatch, clean_env):
    """Warning should only be emitted once per process."""
    # Initialize git repo
    subprocess.run(
        ["git", "init"],
        cwd=tmp_path,
        capture_output=True,
        check=True,
        env={**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    )
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=tmp_path,
        capture_output=True,
        check=True
    )
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=tmp_path,
        capture_output=True,
        check=True
    )

    # Create .env without .gitignore
    env_file = tmp_path / ".env"
    env_file.write_text("AGENT_UTILS_TEST_X=value\n")

    monkeypatch.chdir(tmp_path)

    # Capture warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")

        # First call - should warn
        agent_utils.env.load_project_env()

        # Second call - should not warn
        agent_utils.env.load_project_env()

        # Count UserWarnings about git-ignored
        env_warnings = [warning for warning in w if issubclass(warning.category, UserWarning) and "git-ignored" in str(warning.message)]
        assert len(env_warnings) == 1
