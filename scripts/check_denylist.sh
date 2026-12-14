#!/usr/bin/env bash
# Pre-push hook: check for denied terms in files and commit metadata.
# Usage: check_denylist.sh [denylist_path]
# Default denylist path: .denylist

set -euo pipefail

DENYLIST="${1:-.denylist}"

# If denylist file doesn't exist, print notice and exit 0
if [[ ! -f "$DENYLIST" ]]; then
    echo "Notice: $DENYLIST not found. Skipping denylist check."
    exit 0
fi

# Track if any violations found
violations_found=0

# Read denylist line by line (macOS bash 3.2 compatible - no mapfile)
while IFS= read -r line || [[ -n "$line" ]]; do
    # Trim leading/trailing whitespace and CR
    term=$(echo "$line" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' -e 's/\r$//')

    # Skip empty lines after trimming and comments
    if [[ -z "$term" || "$term" =~ ^# ]]; then
        continue
    fi

    # Check for term in tracked files using git grep (case-insensitive, fixed-string)
    # -i = case-insensitive, -F = fixed string (not regex), -l = files with matches, -e = pattern
    if git grep -i -F -l -e "$term" 2>/dev/null; then
        violations_found=1
    fi

    # Check for term in commit history content and messages
    # Using git log with -p (patch) and %B (commit message body)
    # Note: grep -q can cause SIGPIPE (exit 141) when it closes early, which is fine
    if (git log --all -p --format='%B' 2>/dev/null || true) | grep -iqF -e "$term"; then
        echo "Found denied term in commit history"
        violations_found=1
    fi

    # Check for term in commit metadata (author email, author name, committer email, committer name)
    # Using git log to get all metadata, then grep for the term
    # Note: grep -q can cause SIGPIPE (exit 141) when it closes early, which is fine
    if (git log --all --format='%ae %an %ce %cn' 2>/dev/null || true) | grep -iqF -e "$term"; then
        echo "Found denied term in commit metadata"
        violations_found=1
    fi
done < "$DENYLIST"

# Exit with appropriate code
if [[ $violations_found -eq 1 ]]; then
    exit 1
fi

exit 0
