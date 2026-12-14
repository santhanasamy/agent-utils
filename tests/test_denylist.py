"""Tests for scripts/check_denylist.sh."""

import subprocess
import tempfile
from pathlib import Path

# Path to the denylist script (relative to this test file)
SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_denylist.sh"


def test_no_denylist_passes():
    """Script exits 0 when .denylist file is missing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)

        # Initialize git repo
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test User",
             "init"], cwd=repo, check=True, capture_output=True
        )

        # Create and commit a file
        (repo / "test.txt").write_text("hello world\n")
        subprocess.run(["git", "add", "test.txt"], cwd=repo, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test User",
             "commit", "-m", "initial"],
            cwd=repo, check=True, capture_output=True
        )

        # Run check_denylist.sh (no .denylist file)
        result = subprocess.run(
            [str(SCRIPT)], cwd=repo, capture_output=True, text=True
        )

        assert result.returncode == 0, f"Expected exit 0, got {result.returncode}"


def test_term_in_file_blocks():
    """Script exits 1 when denylist term is found in a committed file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)

        # Initialize git repo
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test User",
             "init"], cwd=repo, check=True, capture_output=True
        )

        # Create denylist
        (repo / ".denylist").write_text("acmecorp\n")

        # Create and commit a file containing the term (different case)
        (repo / "config.py").write_text("AWS_PROFILE = 'AcmeCorp-prod'\n")
        subprocess.run(["git", "add", "config.py"], cwd=repo, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test User",
             "commit", "-m", "add config"],
            cwd=repo, check=True, capture_output=True
        )

        # Run check_denylist.sh
        result = subprocess.run(
            [str(SCRIPT)], cwd=repo, capture_output=True, text=True
        )

        assert result.returncode == 1, f"Expected exit 1, got {result.returncode}"
        assert "config.py" in result.stdout, "Stdout should contain the filename"
        # Verify the denylist term itself is NOT echoed
        assert "acmecorp" not in result.stdout.lower(), "Stdout should NOT contain the denylist term"


def test_term_in_author_blocks():
    """Script exits 1 when denylist term is found in commit metadata."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)

        # Initialize git repo
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test User",
             "init"], cwd=repo, check=True, capture_output=True
        )

        # Create denylist
        (repo / ".denylist").write_text("acmecorp\n")

        # Create and commit a file with work email
        (repo / "readme.txt").write_text("hello\n")
        subprocess.run(["git", "add", "readme.txt"], cwd=repo, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.email=me@acmecorp.com", "-c", "user.name=Dev User",
             "commit", "-m", "initial"],
            cwd=repo, check=True, capture_output=True
        )

        # Run check_denylist.sh
        result = subprocess.run(
            [str(SCRIPT)], cwd=repo, capture_output=True, text=True
        )

        assert result.returncode == 1, f"Expected exit 1, got {result.returncode}"
        assert "commit metadata" in result.stdout.lower(), "Stdout should mention commit metadata"


def test_clean_passes():
    """Script exits 0 when denylist exists but no terms are found."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)

        # Initialize git repo
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test User",
             "init"], cwd=repo, check=True, capture_output=True
        )

        # Create denylist
        (repo / ".denylist").write_text("acmecorp\n")

        # Create and commit a clean file
        (repo / "clean.py").write_text("print('hello world')\n")
        subprocess.run(["git", "add", "clean.py"], cwd=repo, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test User",
             "commit", "-m", "add clean file"],
            cwd=repo, check=True, capture_output=True
        )

        # Run check_denylist.sh
        result = subprocess.run(
            [str(SCRIPT)], cwd=repo, capture_output=True, text=True
        )

        assert result.returncode == 0, f"Expected exit 0, got {result.returncode}"


def test_term_in_history_blocks():
    """Script exits 1 when denylist term was committed then removed (history scan)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)

        # Initialize git repo
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test User",
             "init"], cwd=repo, check=True, capture_output=True
        )

        # Create denylist
        (repo / ".denylist").write_text("acmecorp\n")

        # Commit 1: Add a file with the denylist term
        (repo / "config.py").write_text("AWS_PROFILE = 'AcmeCorp-prod'\n")
        subprocess.run(["git", "add", "config.py"], cwd=repo, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test User",
             "commit", "-m", "add config with acmecorp"],
            cwd=repo, check=True, capture_output=True
        )

        # Commit 2: Remove the file (clean working tree)
        (repo / "config.py").unlink()
        subprocess.run(["git", "add", "config.py"], cwd=repo, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test User",
             "commit", "-m", "remove config"],
            cwd=repo, check=True, capture_output=True
        )

        # Run check_denylist.sh - should still catch the term in history
        result = subprocess.run(
            [str(SCRIPT)], cwd=repo, capture_output=True, text=True
        )

        assert result.returncode == 1, f"Expected exit 1 (history contains term), got {result.returncode}"
        assert "commit history" in result.stdout.lower(), "Stdout should mention commit history"


def test_crlf_denylist():
    """Script handles CRLF line endings in denylist file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Path(tmpdir)

        # Initialize git repo
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test User",
             "init"], cwd=repo, check=True, capture_output=True
        )

        # Create denylist with CRLF line endings and whitespace
        (repo / ".denylist").write_bytes(b"  acmecorp  \r\n  forbidden-term  \r\n")

        # Create and commit a file containing one of the terms
        (repo / "config.py").write_text("AWS_PROFILE = 'AcmeCorp-prod'\n")
        subprocess.run(["git", "add", "config.py"], cwd=repo, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test User",
             "commit", "-m", "add config"],
            cwd=repo, check=True, capture_output=True
        )

        # Run check_denylist.sh - should catch the term despite CRLF and whitespace
        result = subprocess.run(
            [str(SCRIPT)], cwd=repo, capture_output=True, text=True
        )

        assert result.returncode == 1, f"Expected exit 1, got {result.returncode}"
        assert "config.py" in result.stdout, "Should find the file with the term"
