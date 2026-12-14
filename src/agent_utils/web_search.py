"""Web search utilities using Valyu.

This module requires extra dependencies. Install with:
    pip install 'agent-utils[search]'
"""

from typing import Dict, Any

try:
    from valyu import Valyu
except ImportError as e:
    raise ImportError(
        "agent_utils.web_search needs extra dependencies: pip install 'agent-utils[search]'"
    ) from e

from agent_utils.env import load_project_env


def web_search_using_valyu(search_query: str) -> Dict[str, Any]:
    """Perform a web search using Valyu.

    Args:
        search_query: The search query string.

    Returns:
        A dictionary containing search results from Valyu.
    """
    load_project_env()
    valyu = Valyu()
    return valyu.search(search_query)
