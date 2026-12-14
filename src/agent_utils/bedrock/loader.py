"""AWS Bedrock utilities with lazy initialization and environment-based configuration.

SSL trust-store setup runs in ``agent_utils.__init__`` before this module loads.
"""

import os
from functools import cache
from typing import Any, Sequence

import boto3
from agent_utils.env import load_project_env
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_aws import BedrockEmbeddings, ChatBedrock
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool

# Constants
model_claude_sonnet_id = "us.anthropic.claude-sonnet-5-5"
model_claude_haiku_id = "us.anthropic.claude-haiku-5-5"

@cache
def get_bedrock_settings() -> tuple[str, str]:
    """
    Read AWS Bedrock settings from environment variables.

    Returns:
        tuple[str, str]: (profile_name, region_name)

    Raises:
        RuntimeError: If required environment variables are missing or empty.
    """
    load_project_env()

    profile_name = os.getenv("ANTHROPIC_BEDROCK_PROFILE_NAME", "").strip()
    region_name = os.getenv("ANTHROPIC_BEDROCK_REGION_NAME", "").strip()

    missing = []
    if not profile_name:
        missing.append("ANTHROPIC_BEDROCK_PROFILE_NAME")
    if not region_name:
        missing.append("ANTHROPIC_BEDROCK_REGION_NAME")

    if missing:
        raise RuntimeError(
            f"Missing or empty environment variable(s): {', '.join(missing)}. "
            f"Please set them in .env"
        )

    return profile_name, region_name

@cache
def get_session() -> boto3.Session:
    """
    Get or create a cached boto3 Session with configured profile and region.

    Returns:
        boto3.Session: Configured AWS session.
    """
    profile_name, region_name = get_bedrock_settings()
    return boto3.Session(profile_name=profile_name, region_name=region_name)


@cache
def get_bedrock_client():
    """
    Get or create a cached Bedrock runtime client.

    Returns:
        boto3.client: Bedrock runtime client.
    """
    session = get_session()
    return session.client("bedrock-runtime")


@cache
def get_llm() -> BaseChatModel:
    """
    Get or create a cached ChatBedrock model using Haiku.

    Returns:
        BaseChatModel: Configured ChatBedrock model.
    """
    client = get_bedrock_client()
    _, region_name = get_bedrock_settings()
    return ChatBedrock(
        client=client,
        model_id=model_claude_haiku_id,
        region_name=region_name
    )


@cache
def get_llm_judge() -> BaseChatModel:
    """
    Get or create a cached ChatBedrock model using Sonnet for judging.

    Returns:
        BaseChatModel: Configured ChatBedrock model.
    """
    client = get_bedrock_client()
    _, region_name = get_bedrock_settings()
    return ChatBedrock(
        client=client,
        model_id=model_claude_sonnet_id,
        region_name=region_name
    )


def load_env():
    """Load environment variables from .env file."""
    load_project_env()


def get_claude_chat_agent(
    tools: Sequence[BaseTool] | None = None,
    system_prompt: str | None = None,
    context_schema: type | None = None,
    response_format: Any = None,
    name: str | None = None,
):
    """
    Create a Claude chat agent with the Haiku model.

    Args:
        tools: Optional sequence of tools for the agent.
        system_prompt: Optional system prompt.
        context_schema: Optional context schema type.
        response_format: Optional response format.
        name: Optional agent name.

    Returns:
        Agent instance configured with the Haiku model.
    """
    return create_agent(
        model=get_llm(),
        tools=tools,
        system_prompt=system_prompt,
        context_schema=context_schema,
        response_format=response_format,
        name=name,
    )


def get_bedrock_chat_model(
    model_id: str | None = None,
    temperature: float | None = None,
    max_tokens: int = 4096,
) -> BaseChatModel:
    """
    Build a chat model using init_chat_model.

    Args:
        model_id: Optional model ID. Defaults to Haiku if not provided.
        temperature: Optional sampling temperature. Omitted from the request when
            None (default), since newer Claude models reject `temperature`.
        max_tokens: Maximum tokens to generate (default: 4096).

    Returns:
        BaseChatModel: Configured chat model.
    """
    profile_name, region_name = get_bedrock_settings()
    kwargs: dict[str, Any] = {}
    if temperature is not None:
        kwargs["temperature"] = temperature
    return init_chat_model(
        model=model_id or model_claude_haiku_id,
        model_provider="bedrock",
        region_name=region_name,
        credentials_profile_name=profile_name,
        max_tokens=max_tokens,
        **kwargs,
    )


def get_claude_judge_agent(
    tools: Sequence[BaseTool] | None = None,
    system_prompt: str | None = None,
    context_schema: type | None = None,
    response_format: Any = None,
    name: str | None = None,
):
    """
    Create a Claude judge agent with the Sonnet model.

    Args:
        tools: Optional sequence of tools for the agent.
        system_prompt: Optional system prompt.
        context_schema: Optional context schema type.
        response_format: Optional response format.
        name: Optional agent name.

    Returns:
        Agent instance configured with the Sonnet model.
    """
    return create_agent(
        model=get_llm_judge(),
        tools=tools,
        system_prompt=system_prompt,
        context_schema=context_schema,
        response_format=response_format,
        name=name,
    )


def get_bedrock_embedding():
    """
    Get a Bedrock embeddings instance.

    Returns:
        BedrockEmbeddings: Configured embeddings instance.
    """
    return BedrockEmbeddings(
        client=get_bedrock_client(),
        model_id="amazon.titan-embed-text-v2:0"
    )


def __getattr__(name: str):
    """
    Provide backward compatibility for module-level names.

    Args:
        name: Attribute name being accessed.

    Returns:
        The requested attribute value.

    Raises:
        AttributeError: If the attribute is not recognized.
    """
    if name == "session":
        return get_session()
    elif name == "bedrock_client":
        return get_bedrock_client()
    elif name == "region":
        _, region_name = get_bedrock_settings()
        return region_name
    elif name == "llm":
        return get_llm()
    elif name == "llm_judge":
        return get_llm_judge()
    else:
        raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
