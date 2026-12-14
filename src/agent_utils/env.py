"""Project environment loading and .env leak detection."""

import os
import pathlib
import subprocess
import warnings

from dotenv import find_dotenv, load_dotenv

# Private flag for once-per-process warning check
_checked = False


def load_project_env() -> pathlib.Path | None:
    """
    Find and load project .env file.

    Uses python-dotenv's find_dotenv(usecwd=True) to search up from cwd.
    Loads with override=False, so shell environment wins.
    On first call per process, checks if .env is git-ignored and warns if not.

    Returns:
        Path to loaded .env file, or None if not found.
    """
    global _checked

    # Find .env file
    env_path = find_dotenv(usecwd=True)

    if not env_path:
        return None

    env_file = pathlib.Path(env_path)

    # Load with override=False (shell env wins)
    load_dotenv(env_file, override=False)

    # Check if git-ignored (once per process, after loading so flag can be in .env)
    if not _checked:
        check_env_ignored(env_file)
        _checked = True

    return env_file


def check_env_ignored(path: pathlib.Path) -> bool:
    """
    Check if .env file is git-ignored and warn if not.

    Args:
        path: Path to .env file to check.

    Returns:
        True if safe (ignored, not in git repo, git missing, or skip flag set).
        False if not ignored and warning was emitted.
    """
    # Skip if flag is set to truthy value (1, true, yes - case-insensitive)
    skip_value = os.environ.get("AGENT_UTILS_SKIP_ENV_CHECK", "").lower()
    if skip_value in ("1", "true", "yes"):
        return True

    # Run git check-ignore
    try:
        result = subprocess.run(
            ["git", "check-ignore", "-q", str(path)],
            cwd=path.parent,
            capture_output=True,
            check=False
        )

        # Exit 0 = ignored (safe)
        if result.returncode == 0:
            return True

        # Exit 1 = not ignored (warn)
        if result.returncode == 1:
            warnings.warn(
                f".env is not git-ignored: {path}. Add '.env' to .gitignore so secrets are never committed.",
                UserWarning,
                stacklevel=2
            )
            return False

        # Exit 128 or other = not a git repo or other error (treat as safe)
        return True

    except FileNotFoundError:
        # git not installed (treat as safe)
        return True
