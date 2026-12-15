# Agent-utils

A small Python library for building and orchestrating LangChain / LangGraph agents on **AWS Bedrock**. Install it once and skip the setup code you would otherwise copy into every agent project.

What it gives you:

- **Bedrock agent starters**: ready-made Claude chat models, judge models, embeddings and `create_agent` agents (`agent_utils.bedrock`), plus model and inference-profile discovery (`agent_utils.bedrock.management`).
- **Bedrock profile from `.env`**: reads the AWS profile and region from your project's git-ignored `.env`. A committed `base.env` holds placeholders only, and the library warns you if your `.env` isn't git-ignored.
- **Conversation printing**: shows agent/user messages as a chat-style transcript, with user, AI, tool calls and tool results laid out separately (`agent_utils.print_utils`).
- **Web search with Valyu**: a one-call search helper for agent tools (`agent_utils.web_search`).
- **Works behind corporate proxies**: on import it switches Python to the OS certificate store (`truststore`), so HTTPS works behind TLS-inspecting proxies such as Zscaler.

## Install

### From GitHub Release

Download the latest wheel from the [Releases page](https://github.com/santhanasamy/agent-utils/releases):

```bash
# Download the release wheel
gh release download vX.Y.Z -R santhanasamy/agent-utils -p '*.whl' -D wheels/

# Install with all extras
pip install "./wheels/agent_utils-X.Y.Z-py3-none-any.whl[all]"

# Or install only what you need
pip install "./wheels/agent_utils-X.Y.Z-py3-none-any.whl[bedrock,search]"
```

### Through Pip (e.g. in a notebook)

```python
# Option A: the released wheel (pinned, recommended)
%pip install "agent_utils[all] @ https://github.com/santhanasamy/agent-utils/releases/download/v0.1.0/agent_utils-0.1.0-py3-none-any.whl"

# Option B: straight from git, at the tag
%pip install "agent_utils[all] @ git+https://github.com/santhanasamy/agent-utils.git@v0.1.0"
```

To install only some features, swap `[all]` for `[bedrock,print]`, `[search]` and so on. Restart the kernel after installing.

Once the repository is public, the Release asset URL works without authentication.

### As a Dependency in Your Project

**With uv (recommended):**

```bash
# From the release wheel
uv add "agent_utils[all] @ https://github.com/santhanasamy/agent-utils/releases/download/v0.1.0/agent_utils-0.1.0-py3-none-any.whl"

# Or from the git tag
uv add "agent_utils[all] @ git+https://github.com/santhanasamy/agent-utils.git@v0.1.0"
```

**In `pyproject.toml` by hand:**

```toml
[project]
dependencies = [
    "agent_utils[bedrock,print] @ git+https://github.com/santhanasamy/agent-utils.git@v0.1.0",
]
```

If your project builds with **hatchling**, also add this, or the build rejects the URL dependency:

```toml
[tool.hatch.metadata]
allow-direct-references = true
```

With uv you can keep the requirement as a plain name and put the source in a separate table:

```toml
[project]
dependencies = ["agent_utils[all]"]

[tool.uv.sources]
agent_utils = { git = "https://github.com/santhanasamy/agent-utils.git", tag = "v0.1.0" }
```

**In `requirements.txt`:**

```
agent_utils[all] @ git+https://github.com/santhanasamy/agent-utils.git@v0.1.0
```

**Notes:**

- **Pin a tag:** always use one, like `@v0.1.0`, so builds stay reproducible.
- **While the repo is private:**
  - The git form needs credentials. Use `git+ssh://git@github.com/santhanasamy/agent-utils.git@v0.1.0`, or have `gh auth login` / a git credential helper set up.
  - The release-asset URL won't work without auth, so use the git form until the repo is public.
- **Local development:** `uv add --editable ../agent-utils` points the dependency at a local checkout instead.

### Editable Install (for library development)

Clone the repository and install in editable mode:

```bash
git clone https://github.com/santhanasamy/agent-utils.git
cd agent-utils
uv sync --all-extras
```

## Dependencies & Extras

The library uses a minimal core with optional extras for specific features:

| Extra | Packages | Purpose |
|---|---|---|
| (core) | `truststore`, `python-dotenv`, `pydantic`, `pydantic-settings` | SSL trust store, environment loading, settings |
| `bedrock` | `boto3`, `langchain`, `langchain-aws`, `langchain-core` | AWS Bedrock LLMs, embeddings, agents |
| `search` | `valyu` | Web search integration |
| `print` | `langchain-core` | Pretty-printing conversations |
| `all` | All of the above | Everything |

**Build configuration:**
- Build backend: `hatchling`
- Requires Python: `>=3.11`
- Package includes: `src/agent_utils/` (wheel); `base.env` is in the source distribution only

**Development group:**
- `pytest>=8`, `pre-commit>=3`

Install with `uv sync --all-extras --group dev` for development.

## Configuration

### Environment Variables

Copy `base.env` to your project's root `.env` (which is git-ignored):

```bash
cp base.env .env
# Edit .env with your real values
```

The library searches for `.env` files starting from the current working directory and walks upward. Shell environment variables always take precedence.

**Key variables:**

| Variable | Required by | Example |
|---|---|---|
| `ANTHROPIC_BEDROCK_PROFILE_NAME` | Bedrock helpers | `my-aws-profile` |
| `ANTHROPIC_BEDROCK_REGION_NAME` | Bedrock helpers | `us-east-1` |
| `VALYU_API_KEY` | Web search | `your-valyu-api-key` |
| `OPENAI_API_KEY` | (optional) | |
| `TAVILY_API_KEY` | (optional) | |
| `ANTHROPIC_API_KEY` | (optional) | |
| `GOOGLE_API_KEY` | (optional) | |
| `LANGSMITH_API_KEY` | LangSmith tracing | |
| `LANGSMITH_TRACING` | LangSmith tracing | `true` or `false` |
| `LANGSMITH_PROJECT` | LangSmith tracing | Your project name |
| `AGENT_UTILS_SKIP_ENV_CHECK` | Skip .env warnings | `1`, `true`, or `yes` (case-insensitive) |

**AWS credentials** come from the named profile, so log in first:

```bash
aws sso login --profile my-aws-profile
```

**`.env` git-ignore warning:** When a `.env` file is found but is not git-ignored, the library emits a one-time `UserWarning` asking you to add `.env` to `.gitignore`. If no `.env` file exists, no warning is shown. Set `AGENT_UTILS_SKIP_ENV_CHECK=1` (or `true`, `yes`) to suppress this check.

## Keeping Secrets Safe

The library includes multiple layers of secret protection:

1. **Git ignore:** `.env`, `.denylist`, `*.pem`, `*.key` are automatically ignored
2. **`SecretStr` masking:** `Settings` uses Pydantic's `SecretStr` for API keys, so they won't leak in logs or reprs
3. **Gitleaks pre-commit hook:** Scans for secrets before every commit (requires `gitleaks` on PATH — see Development section)
4. **Custom denylist pre-push hook:** Checks for company names, work emails, AWS profile names, etc.

### Setting up the denylist

Create a `.denylist` file at the repository root (git-ignored):

```bash
cp .denylist.example .denylist
# Add your own terms, one per line:
#   - Company domain (e.g., acmecorp.com)
#   - Work GitHub username
#   - AWS profile names from your .aws/config
#   - Project codenames
```

The `check_denylist.sh` script searches all tracked files and commit metadata case-insensitively. It runs on `pre-push` via `pre-commit`.

### Notebook best practices

When working in Jupyter notebooks:
- Clear outputs before committing (`Edit → Clear All Outputs`)
- Never hardcode API keys or credentials in cells
- Use `from agent_utils import load_project_env` to load from `.env` (avoid `%env` magic which embeds secrets in cell source)

## SSL Trust Store (Corporate Proxy)

Behind a TLS-inspecting proxy (e.g., Zscaler), Python HTTPS calls fail with certificate errors. This library automatically injects the OS trust store so Python trusts your corporate root CA.

**This happens automatically on `import agent_utils`** (or any `agent_utils.*` import), once per process.

```python
import agent_utils  # Trust store injection happens here

# Check if it's initialized
print(agent_utils.is_trust_store_initialized())  # -> True
```

**Manual control:**

```python
from agent_utils import init_trust_store, is_trust_store_initialized

init_trust_store()           # True first time, False afterwards (no-op)
init_trust_store(force=True) # Re-inject anyway
is_trust_store_initialized() # -> True
```

**Import order matters:** Import `agent_utils` **before** creating HTTP clients (boto3, requests, httpx) so they pick up the patched SSL context.

### Corporate Proxy Troubleshooting

If you're behind a TLS-inspecting corporate proxy and experience issues:

**Git over HTTP/2 failures:** Some corporate proxies don't handle HTTP/2 well. Force HTTP/1.1 in the repository:

```bash
git config http.version HTTP/1.1
```

**Python HTTPS works automatically** because `agent_utils` injects the OS trust store via `truststore`.

**uv certificate errors:** If `uv` commands fail with certificate errors, use native TLS:

```bash
UV_NATIVE_TLS=1 uv sync
UV_NATIVE_TLS=1 uv build
```

## Module Reference

### SSL & Trust Store

**Functions:**

| Function | Purpose |
|---|---|
| `init_trust_store(force=False)` | Use the OS trust store for SSL. Idempotent unless forced. |
| `is_trust_store_initialized()` | Whether it has run in this process. |

Automatically called on `import agent_utils`.

### Bedrock Loaders (`agent_utils.bedrock`)

All clients and models are created lazily and cached.

**Functions:**

| Function | Returns |
|---|---|
| `get_llm()` | `ChatBedrock` with Claude Haiku 5.5 (default model) |
| `get_llm_judge()` | `ChatBedrock` with Claude Sonnet 5.5 (for evaluation/judging) |
| `get_bedrock_chat_model(model_id=None, temperature=None, max_tokens=4096)` | Chat model via `init_chat_model`; any Bedrock model ID |
| `get_claude_chat_agent(tools=, system_prompt=, ...)` | `create_agent` agent on Haiku |
| `get_claude_judge_agent(tools=, system_prompt=, ...)` | `create_agent` agent on Sonnet |
| `get_bedrock_embedding()` | `BedrockEmbeddings` (Titan Text v2) |
| `get_session()` / `get_bedrock_client()` | Cached `boto3` session / `bedrock-runtime` client |
| `get_bedrock_settings()` | `(profile_name, region_name)` from env; raises if missing |

**Default model IDs:**
- Haiku: `us.anthropic.claude-haiku-5-5`
- Sonnet: `us.anthropic.claude-sonnet-5-5`
- Embedding: `amazon.titan-embed-text-v2:0`
- `max_tokens=4096` by default
- `temperature` omitted by default (newer Claude models reject it)

**Examples:**

```python
from agent_utils.bedrock import get_llm, get_bedrock_chat_model, get_claude_chat_agent

# Simple LLM (default Haiku)
llm = get_llm()
print(llm.invoke("What is LangGraph?").content)

# Custom model and temperature
llm = get_bedrock_chat_model(model_id="us.anthropic.claude-sonnet-5-5", temperature=0.7)

# Agent with tools
def my_tool(query: str) -> str:
    """Search the knowledge base."""
    return "Result for: " + query

agent = get_claude_chat_agent(tools=[my_tool], system_prompt="You are helpful.")
result = agent.invoke({"messages": [("user", "Search for LangGraph")]})
print(result["messages"][-1].content)
```

### Bedrock Management (`agent_utils.bedrock.management`)

Model discovery functions. Takes a **management** client (`"bedrock"`, not `"bedrock-runtime"`).

**Functions:**

| Function | Purpose |
|---|---|
| `get_available_models(client)` | List all available models |
| `get_enabled_models(client, provider=None)` | List enabled models, optionally filtered by provider |
| `get_inference_profiles(client, provider_filter=None)` | List inference profiles |

**Example:**

```python
from agent_utils.bedrock import get_session
from agent_utils.bedrock.management import (
    get_enabled_models,
    get_inference_profiles,
)

# Create management client
mgmt = get_session().client("bedrock")

# Query models
models = get_enabled_models(mgmt, provider="Anthropic")
profiles = get_inference_profiles(mgmt, provider_filter="anthropic")

for model in models:
    print(model["model_id"], model["name"], model["provider"], model["status"])
```

### Web Search (`agent_utils.web_search`)

**Function:**

| Function | Purpose |
|---|---|
| `web_search_using_valyu(search_query: str)` | Perform web search using Valyu API |

Requires `VALYU_API_KEY` in environment or `.env`.

**Example:**

```python
from agent_utils.web_search import web_search_using_valyu

results = web_search_using_valyu("latest LangGraph release notes")
print(results)
```

### Settings (`agent_utils.settings`)

Pydantic-settings based configuration. Reads your project's `.env` file (walking upward from cwd). Shell environment variables override everything.

**Class:**

| Class | Purpose |
|---|---|
| `Settings()` | Load all configuration with validation |

**Example:**

```python
from agent_utils.settings import Settings

settings = Settings()
print(settings.langsmith_project)
print(settings.valyu_api_key.get_secret_value())  # SecretStr unwrap
```

API keys are stored as `SecretStr` and masked in logs/reprs.

### Print Utils (`agent_utils.print_utils`)

Pretty-print LangGraph/LangChain conversation outputs.

**Function:**

| Function | Purpose |
|---|---|
| `print_conversation(response_arg)` | Format agent messages with emojis |

Displays: 🧑 user (left), 🤖 AI (right), 🔧 tool calls, ⚙️ tool results (centered).

**Example:**

```python
from agent_utils.print_utils import print_conversation
from agent_utils.bedrock import get_claude_chat_agent

def my_tool(query: str) -> str:
    """Search the knowledge base."""
    return "Result for: " + query

agent = get_claude_chat_agent(tools=[my_tool])
result = agent.invoke({"messages": [("user", "hi")]})
print_conversation(result)
```

### Environment Loading (`agent_utils.env`)

**Function:**

| Function | Purpose |
|---|---|
| `load_project_env()` | Explicitly load `.env` from project root |

**Not** automatically called on `import agent_utils` — only trust store injection happens on import. Helpers that need environment variables call `load_project_env()` lazily.

**Example:**

```python
from agent_utils.env import load_project_env

load_project_env()  # Loads .env if not already loaded
```

## Releasing a New Version

1. **Update version in `pyproject.toml`:**

   ```toml
   [project]
   version = "0.2.0"
   ```

2. **Commit and push:**

   ```bash
   git add pyproject.toml
   git commit -m "Bump version to 0.2.0"
   git push origin main
   ```

3. **Create and push a tag:**

   ```bash
   git tag v0.2.0
   git push origin v0.2.0
   ```

4. **GitHub Actions will automatically:**
   - Verify the tag matches `pyproject.toml` version
   - Build the wheel with `uv build`
   - Create a GitHub Release with the wheel attached
   - Generate release notes from recent commits

5. **Download the release:**

   ```bash
   gh release download v0.2.0 -R santhanasamy/agent-utils -p '*.whl' -D wheels/
   ```

The release workflow fails if the tag doesn't match the version in `pyproject.toml` (e.g., tag `v0.2.0` must match version `0.2.0`).

## Development

### Setup

1. **Clone and install:**

   ```bash
   git clone https://github.com/santhanasamy/agent-utils.git
   cd agent-utils
   uv sync --all-extras --group dev
   ```

2. **Install pre-commit hooks:**

   ```bash
   uv run pre-commit install
   ```

   **Note:** The gitleaks hook runs as a `language: system` hook, so you need `gitleaks` on your PATH:

   ```bash
   # macOS
   brew install gitleaks

   # Linux
   # See https://github.com/gitleaks/gitleaks#installing

   # Verify
   gitleaks version
   ```

3. **Create your `.denylist`:**

   ```bash
   cp .denylist.example .denylist
   # Add work email domain, company name, AWS profile names, etc.
   ```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_bedrock.py

# Run specific test
uv run pytest tests/test_bedrock.py::test_get_bedrock_settings_raises_if_missing
```

All tests are offline (no AWS, no network, no real `.env`).

### Pre-commit Hooks

The repository uses several pre-commit hooks:

- **check-added-large-files, detect-private-key, end-of-file-fixer, trailing-whitespace, check-yaml:** Standard checks
- **gitleaks:** Scans for secrets (runs locally, requires `gitleaks` on PATH)
- **check_denylist.sh:** Pre-push hook checking for denied terms (company names, work emails, etc.)

Run all hooks manually:

```bash
uv run pre-commit run --all-files
```

## License

MIT License — see [LICENSE](LICENSE) for details.
