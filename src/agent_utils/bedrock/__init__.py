"""AWS Bedrock utilities for agent_utils.

This module requires extra dependencies. Install with:
    pip install 'agent-utils[bedrock]'
"""

try:
    from agent_utils.bedrock.loader import (
        get_bedrock_chat_model,
        get_bedrock_client,
        get_bedrock_embedding,
        get_bedrock_settings,
        get_claude_chat_agent,
        get_claude_judge_agent,
        get_llm,
        get_llm_judge,
        get_session,
        load_env,
        model_claude_haiku_id,
        model_claude_sonnet_id,
    )
except ImportError as e:
    raise ImportError(
        "agent_utils.bedrock needs extra dependencies: pip install 'agent-utils[bedrock]'"
    ) from e

__all__ = [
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
