"""SSL trust-store setup for networks behind a TLS-inspecting corporate proxy.

Python's ``ssl`` module ships its own CA list, so certificates re-signed by a
corporate proxy fail verification. ``truststore`` makes ``ssl`` use the OS
trust store (macOS Keychain / Windows cert store), where the corporate root
CA is already installed.
"""

import truststore

_initialized = False


def init_trust_store(force: bool = False) -> bool:
    """Route all SSL verification through the OS trust store.

    Safe to call any number of times; the injection happens once per process.
    It runs automatically on ``import agent_utils``, so an explicit call is only
    needed when ``agent_utils`` has not been imported yet.

    Args:
        force: Re-inject even if already initialized.

    Returns:
        True if the injection ran on this call, False if it was already active.
    """
    global _initialized
    if _initialized and not force:
        return False
    truststore.inject_into_ssl()
    _initialized = True
    return True


def is_trust_store_initialized() -> bool:
    """Return True if ``init_trust_store`` has run in this process."""
    return _initialized
