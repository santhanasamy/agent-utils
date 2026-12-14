"""AWS Bedrock management-plane helpers (model and inference-profile discovery).

Each function takes a Bedrock management client (``boto3`` service ``"bedrock"``,
not ``"bedrock-runtime"``) as its first argument, e.g.::

    from agent_utils.bedrock import get_session

    mgmt_client = get_session().client("bedrock")
    get_enabled_models(mgmt_client, provider="Anthropic")
"""

from botocore.client import BaseClient


def get_available_models(
    mgmt_client: BaseClient, provider: str | None = None
) -> list[dict[str, str]]:
    """List all foundation models, optionally filtered by provider (e.g. 'Anthropic')."""
    kwargs = {}
    if provider:
        kwargs["byProvider"] = provider
    response = mgmt_client.list_foundation_models(**kwargs)
    return [
        {
            "model_id": m["modelId"],
            "name": m.get("modelName", ""),
            "provider": m.get("providerName", ""),
            "status": m.get("modelLifecycle", {}).get("status", "UNKNOWN"),
        }
        for m in response.get("modelSummaries", [])
    ]


def get_enabled_models(
    mgmt_client: BaseClient, provider: str | None = None
) -> list[dict[str, str]]:
    """List only ACTIVE models, optionally filtered by provider."""
    return [
        m
        for m in get_available_models(mgmt_client, provider)
        if m["status"] == "ACTIVE"
    ]


def get_inference_profiles(
    mgmt_client: BaseClient, provider_filter: str | None = None
) -> list[dict[str, str]]:
    """List cross-region inference profiles, optionally filtered by provider name."""
    response = mgmt_client.list_inference_profiles()
    profiles = [
        {
            "profile_id": p["inferenceProfileId"],
            "name": p.get("inferenceProfileName", ""),
            "status": p.get("status", "UNKNOWN"),
            "type": p.get("type", ""),
        }
        for p in response.get("inferenceProfileSummaries", [])
    ]
    if provider_filter:
        profiles = [
            p for p in profiles if provider_filter.lower() in p["profile_id"].lower()
        ]
    return profiles
