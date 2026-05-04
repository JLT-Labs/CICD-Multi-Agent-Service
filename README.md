# CI/CD Multi-Agent Service

Production-style multi-agent CI/CD assistant built with FastAPI.

## Capabilities

- Multi-agent flow: `planner-agent` -> `test-agent` -> `build-agent` -> `deploy-agent`
- Long-chain reasoning trace and per-agent decision logs
- Optional LLM integration controlled by environment variables
- CI/CD-ready app containerized for Azure Container Apps

## Quick Start

### Local (Python)

```bash
python -m pip install -e .[dev]
python -m uvicorn app.main:app --reload
```

### Local (Docker)

```bash
docker compose up --build
```

## API Endpoints

- `GET /health`
- `GET /runs`
- `GET /runs/{run_id}`
- `POST /runs`

Request body:

```json
{
  "repository": "org/repo",
  "ref": "main",
  "goal": "Validate and recommend deployment readiness",
  "test_commands": ["python -m pytest -q"]
}
```

## Optional LLM Mode

By default, the service runs without any LLM token usage.

Set these only if you want live LLM summarization:

- `AGENT_LLM_ENABLED=true`
- `OPENAI_API_KEY=...`
- `OPENAI_BASE_URL=https://api.openai.com/v1` (optional override)
- `OPENAI_MODEL=gpt-4.1-mini` (optional override)

## Azure Status Check Behavior

`deploy-agent` performs a live Azure Container Apps health check only when:

- `AZURE_CLI_ENABLED=true`
- `AZURE_CONTAINER_APP_NAME` is set
- `AZURE_RESOURCE_GROUP` is set

If unset, deploy output remains deterministic and marks manual verification required.

## CI/CD Workflows

- `.github/workflows/ci.yml`: unit test + docker build validation
- `.github/workflows/deploy-azure.yml`: OIDC login, infra deploy, image push, container app update
