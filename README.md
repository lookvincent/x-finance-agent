# X Finance Agent

[中文文档](README.zh-CN.md)

X Finance Agent is an open-source, single-user research agent for turning noisy X timelines into structured, reviewable finance signals.

It collects posts from `Following`, `For You`, curated author pools, and selected reply threads, then filters, extracts, clusters, and validates investment-relevant claims over time.

## Why

Financial information on X is high-volume, high-noise, and highly time-sensitive. Most tools stop at summarization. This project is designed to go further:

- detect high-signal finance posts
- extract structured investment events
- analyze useful replies and corrections
- generate daily digests
- keep an event memory for later validation

## Current Scope

- Single-user only
- X login-session based collection via Playwright
- Markdown-first reporting
- PostgreSQL plus pgvector persistence
- Structured LLM pipelines for filtering and extraction

## Planned Capabilities

- Daily digest generation
- Topic clustering and narrative tracking
- Event memory and validation states
- Telegram and Notion delivery
- Weekly cognition-change reports

## Architecture

```text
Scheduler -> Collector -> Normalizer -> Filter Agent -> Extractor Agent
          -> Comment Analyzer -> Aggregation -> Memory -> Validation -> Digest
```

## Quick Start

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd x-finance-agent
```

### 2. Install dependencies

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -U pip
python -m pip install -e .[dev]
playwright install chromium
```

### 3. Configure environment

```bash
copy .env.example .env
```

Set at least:

- `DATABASE_URL`
- `OPENAI_API_KEY`
- `X_CDP_ENDPOINT`
- `X_USER_DATA_DIR`
- `REPORTS_DIR`

### 4. Start PostgreSQL

```bash
docker compose up -d
```

### 5. Run tests

```bash
python -m pytest -v
```

### 6. Run the API

```bash
uvicorn x_finance_agent.main:app --reload
```

### 7. Run one collection cycle against an already logged-in Chrome

Start Chrome with remote debugging enabled, make sure X is already logged in, then run:

```bash
python -m x_finance_agent.scripts.collect_once
```

### 8. Verify CDP connectivity before collection

If you want to confirm that the agent can see your already logged-in Chrome and existing X tabs before running a full collection:

```bash
python -m x_finance_agent.scripts.check_cdp
```

If collection fails repeatedly, the collector can write diagnostic screenshots into `X_DIAGNOSTICS_DIR`.

## Repository Layout

```text
x_finance_agent/
  collector/
  normalizer/
  filtering/
  extraction/
  comments/
  aggregation/
  validation/
  digest/
  delivery/
  workflows/
tests/
alembic/
```

## Status

This repository is currently in active bootstrap. The first public milestone is a working end-to-end daily digest pipeline with schema-validated extraction and file-based delivery.

## Contributing

Issues and pull requests are welcome. Please keep changes focused, covered by tests, and aligned with the project goal: structured finance-signal extraction rather than generic social-media summarization.

## License

MIT. See [LICENSE](LICENSE).
