# Banking Agent

A multi-agent banking chat assistant built as a system design learning project. All data is mock data.

## What it can do

| Area | Actions |
|---|---|
| Accounts | List accounts, balance enquiry |
| Transactions | Transaction details, statement request |
| Service | Change of address, cheque book, KYC update |

## Architecture

```mermaid
flowchart TD
    UI[Streamlit UI] --> API[FastAPI + JWT login]
    API --> C[Coordinator + authorisation]
    C --> A[Accounts agent] --> AM[Accounts MCP] --> D[(Mock bank data)]
    C --> T[Transaction agent] --> TM[Transactions MCP] --> D
    C --> S[Service agent] --> SM[Service MCP] --> D
    C --> SS[(SQLite session store)]
    C -.-> L[Langfuse]
    API -.-> P[Prometheus + Grafana]
```

## How one request works

1. The user logs in and gets a JWT that expires in 15 minutes.
2. The API reads `customer_id` from the token.
3. Personal details in the message are redacted.
4. The coordinator loads recent history and picks a specialist.
5. The specialist calls tools on its MCP server over stdio.
6. Code fills in `customer_id`, so the LLM never chooses it.
7. The reply is redacted, saved and returned, and the run is traced.

## Stack

| Area | Tool |
|---|---|
| Packaging | uv, Python 3.12 |
| Agents and tools | LangChain, MCP |
| LLM | Groq `openai/gpt-oss-120b` |
| API and UI | FastAPI, Streamlit |
| Security | JWT, per-customer tool permissions, Presidio |
| Observability | Langfuse, Prometheus, Grafana |
| Deployment | Docker Compose |

## Project structure

```
src/banking_agent/
  config.py
  api/            main.py, routes.py
  auth/           authentication.py, authorisation.py
  agents/         base.py, coordinator.py, accounts.py, transaction.py, service.py
  mcp_servers/    accounts_server.py, transactions_server.py, service_server.py
  llm/            provider.py
  guardrails/     pii_redaction.py
  memory/         session_store.py
  observability/  tracing.py, metrics.py, cost_tracker.py
  data/           mock_bank.py
ui/chat_app.py
evals/            dataset.jsonl, run_evals.py
scripts/          add_model_price.py
tests/
Dockerfile, docker-compose.yml, prometheus.yml, pyproject.toml
```

`metrics.py` and `cost_tracker.py` are from the first hand-built tracer, replaced by Langfuse and Prometheus.

## Environment variables

```
GROQ_API_KEY=your_key
GROQ_MODEL=openai/gpt-oss-120b
JWT_SECRET=long_random_string
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_BASE_URL=https://cloud.langfuse.com
```

Generate a secret with `uv run python -c "import secrets; print(secrets.token_hex(32))"`.

## Run without Docker

```
uv sync
uv run uvicorn banking_agent.api.main:app --reload
uv run streamlit run ui/chat_app.py   # second terminal
```

## Run

1. Copy `.env.example` to `.env` and fill in the keys.
2. Run `docker compose up --build`.
3. Open the services below.

| Service | URL |
|---|---|
| Chat UI | http://localhost:8501 |
| API docs | http://localhost:8000/docs |
| Raw metrics | http://localhost:8000/metrics |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

Demo users: `C001` / `asha123` (full access) and `C002` / `rahul123` (view only).

## API

`/login` returns a token and `/chat` requires it.

![API docs](docs/images/api-docs.png)

## Observability

### LLM tracing (Langfuse)

Shows each agent, model and tool call with inputs, outputs, latency and cost.

![Langfuse traces](docs/images/langfuse.png)

Register the model price once with `uv run python scripts/add_model_price.py` ($0.15 input, $0.60 output per million tokens; check the Groq console).

### System metrics (Grafana)

Import dashboard `1860` (Node Exporter Full). It shows CPU, memory, network and disk for the Docker host (a Linux VM on Windows).

![Grafana dashboard](docs/images/grafana.png)

### API metrics (Prometheus format)

Request counts and latency per endpoint.

![Metrics endpoint](docs/images/metrics.png)

Prometheus queries:

```
rate(http_requests_total[5m])
rate(http_request_duration_seconds_sum[5m]) / rate(http_request_duration_seconds_count[5m])
process_resident_memory_bytes{job="api"}
rate(process_cpu_seconds_total{job="api"}[5m])
```

In Grafana, add the data source `http://prometheus:9090` first.

## Test

```
uv run pytest
uv run python evals/run_evals.py
```

## Safety

- `customer_id` comes from the login token, never from the LLM.
- Tools are filtered by permission, and account access checks ownership.
- PII that Presidio detects is redacted. Detection can miss some, so use mock data only.

## Build log

| Day | Work |
|---|---|
| 1 | uv project, settings, Groq provider |
| 2 | Mock bank data and tests |
| 3-4 | Accounts, Transactions and Service MCP servers |
| 5-6 | Specialist agents, coordinator and routing |
| 7 | Session store and shared state |
| 8 | FastAPI and Streamlit |
| 9 | Authentication and authorisation |
| 10 | PII redaction with Presidio |
| 11 | Custom tracer, then Langfuse |
| 12 | Agent evals |
| 13 | Tests, Docker Compose, Prometheus, Grafana |
| 14 | README and demo |

## Troubleshooting

| Problem | Fix |
|---|---|
| `No module named 'banking_agent'` | Add the Hatchling build settings to `pyproject.toml`, then `uv sync` |
| `-m` fails with a file path | Use dots: `banking_agent.agents.coordinator` |
| pytest "file not found" | Use `tests/test_mock_bank.py` |
| `Method Not Allowed` on `/chat` | It accepts POST only; use `/docs` or the UI |
| `ChatRequest is not defined` | Define the class in `routes.py` before the endpoint |
| Bot offers an action it can't do | Tell the coordinator which actions are unavailable |
| No cost in Langfuse | Add the model price, then send a new message |

## Limitations and next steps

Demo passwords, in-memory bank data and SQLite. Next: confirmation before changes, audit logs, retries and timeouts, rate limiting, a real database and a self-hosted LLM with vLLM.