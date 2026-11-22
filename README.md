<!-- STATE_TRACKING_ANCHOR: {"last_synced_commit": "e04c0ac", "last_synced_at": "2026-11-22T12:40:00+02:00", "documented_endpoints": 26} -->

# 🎓 LMS AI Co-Pilot

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Qdrant](https://img.shields.io/badge/Qdrant-1.13.2-FF4D5B?style=flat-square&logo=qdrant&logoColor=white)](https://qdrant.tech)
[![Gemini](https://img.shields.io/badge/Gemini-Flash_Lite_3.5-4285F4?style=flat-square&logo=google&logoColor=white)](https://ai.google.dev)
[![Prometheus](https://img.shields.io/badge/Prometheus-v2.54.1-E6522C?style=flat-square&logo=prometheus&logoColor=white)](https://prometheus.io)
[![Alertmanager](https://img.shields.io/badge/Alertmanager-v0.27.0-E6522C?style=flat-square&logo=prometheus&logoColor=white)](https://prometheus.io/docs/alerting/latest/alertmanager/)
[![Grafana](https://img.shields.io/badge/Grafana-v11.2.0-F46800?style=flat-square&logo=grafana&logoColor=white)](https://grafana.com)
[![CI/CD](https://img.shields.io/badge/CI%2FCD-GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)](.github/workflows/ci.yml)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)](https://docker.com)

> **Production-grade AI microservice** powering Unified General Chat, Arabic LMS Hybrid RAG, Universal 821-Screen ERP Navigation, Read-Only MCP Client Foundations, and Video Ingestion Pipelines — built on FastAPI, Qdrant, LangGraph/LangChain, ONNX Reranking, and Multi-Provider LLMs (`Google Gemini`, `Groq`, `Anthropic`).

---

## ✨ Key Features

### 🤖 1. Unified General Chat + LMS RAG + ERP Navigation (`POST /v1/erp/chat/stream`)
- **Multi-Provider LLM Factory (`src/services/erp_copilot/mcp/llm_provider.py`):** Configurable via `CHAT_LLM_PROVIDER` (`google` Gemini 3.5 Flash-Lite default, `groq`, or `anthropic`) with automatic `503`/`429` pre-token fallback to secondary models (`gemini-2.5-flash` / `groq`) and graceful stream termination after substantive output.
- **Static Prompt Prefix Caching (`b3967db`):** Splits static system instructions (`SystemMessage`) from per-turn ERP screen/filter context (`HumanMessage`) and attaches Anthropic `cache_control: {"type": "ephemeral"}` automatically when enabled (`CHAT_PROMPT_CACHE_ENABLED=True`).
- **1-Round Pure Navigation & Clean Formatting (`f7fb94d`, `1dac545`):** Synthesizes deterministic Arabic navigation confirmations immediately without a redundant Round-2 LLM call, forbids LaTeX math corruption in RTL chat, and keeps internal English `screenKey` codes out of user replies.
- **Deferred Citation Guard & MCP-Aware Tool Descriptions (`3888e86`, `38eb528`):** Defers SSE `sources` emission until turn end so negative RAG / empty / general answers never show noisy cards, and dynamically switches `search_lms_lessons` to an optional fallback when MCP knowledge tools are active.
- **History-Bleed & Arabic Anaphora Guards (`a443b1d`, `e04c0ac`):** Stops LLM conversation bleed from overriding user intent (e.g., forwarding `فاتورة المبيعات` when the user asked for `الفواتير`) and resolves pronoun follow-ups (`افتحها`, `افتحه`, `وديني ليها`) against the immediately preceding substantive turn instead of literal echo or stale navigation jumps.

### 🧭 2. Universal 821-Screen Deterministic Navigation Engine (`erp_service.py` & `forms_catalog_service.py`)
- **Sub-5ms 821-Screen Fast-Path (`< 5 ms` in RAM, `33–41 ms` end-to-end tool):** Enriches bridge candidates lacking `path` metadata from `screens_metadata.json`, resolves unambiguous direct screens (`go`), group ambiguities (`ask` across invoices, vouchers, journals, warehouse movements, returns), and unknown non-existent screens (`clarify`) with **zero secondary Gemini calls**.
- **121 Colliding `screen_key` Resolution (`a443b1d`):** `FormsCatalogService._screens_catalog_by_key` and `_enrich_candidate_paths` rank primary operational modules ahead of secondary modules/keywords (e.g., mapping `Sales Types` reliably to `244: فواتير المبيعات` instead of `6055: التعاقدات`), paired with label-aware deduplication and numeric `page_id` matching before string fallback.
- **Payment/Receipt Voucher Synonyms:** Maps Egyptian/MSA phrasing (`سندات الصرف` -> `302: اذن صرف نقدية / شيك`, `سندات القبض` -> `303: اذن استلام نقدية /  شيك`) while separating warehouse vouchers (`306: اذون صرف`, `292: اذون اضافة`).
- **Verified Decision Memory (`erp_decision_memory_service.py`):** Stores user-confirmed routes (`POST /v1/erp/navigation/feedback`) in Qdrant (`erp_decisions`, threshold `0.92`, TTL `90d`) + PostgreSQL (`erp_routing_audit`). Configured thresholds: `ERP_NAV_GO_THRESHOLD = 0.80`, `ERP_NAV_GAP_THRESHOLD = 0.20`, `ERP_NAV_CLARIFY_THRESHOLD = 0.30`.

### 🔌 3. Streamable HTTP MCP Client Foundation (`src/services/erp_copilot/mcp/`)
- **Defense-in-Depth Tool Governance (`client_factory.py`):** Exposes a strict 12-tool read-only/knowledge allowlist matching Dynamic Pro MCP (`search_knowledge`, `read_knowledge`, `find_pages`, `describe_page`, `read_page`, `summarize_page`, `describe_entry`, `print_record`, `describe_word_template`, `describe_report_designer`, `run_report`, `my_columns`), **hard-blocks** 4 mutation tools (`commit_entry`, `commit_report_designer`, `commit_word_template`, `restore_word_template`) at discovery and invocation time, and caps `read_page` output at `12,000` characters (`MCP_READ_PAGE_MAX_CHARS`).
- **Encrypted Per-User OAuth Store (`oauth_store.py`):** Fernet-authenticated ciphertext binding to `(tenant_id, user_id)` in PostgreSQL (`mcp_oauth_tokens` and `mcp_oauth_pkce_states`), failing closed if `MCP_TOKEN_ENCRYPTION_KEY` is missing or invalid.
- **No-MCP Honesty Guard:** When `MCP_ENABLED=False`, live ERP tools stay unbound and system rules prohibit hallucinating balances, invoices, or mutations.

### 📦 4. Unified Blackbox JSONL Session Telemetry (`POST /v1/erp/telemetry`)
- **End-to-End Trace Correlation:** Correlates browser bridge/UI telemetry (`BROWSER.*`) and backend chat/tool/nav events (`CHAT.*`) by `trace_id` inside rotating `logs/erp_sessions/session_*.jsonl` logs (`10 MB` max, `7`-day retention) with automatic secret/Bearer redaction.

### 🔍 5. Hybrid RAG, Caching, Ingestion & Observability (Milestones M01–M12)
- **Two-Tier Fast Ingress & Security Guardrails:** `< 0.05ms` heuristic intent router & dialect/Franco-Arabic jailbreak matrix -> `< 1ms` Tier-1 Exact LRU Cache -> `5–25ms` Tier-2 Qdrant Semantic Cache (`SEMANTIC_CACHE_THRESHOLD = 0.95`, `QDRANT_SEARCH_CANDIDATES_LIMIT = 5`).
- **Hybrid Search & Quantized ONNX Reranking:** BGE-M3 dense + BM25 sparse fusion via RRF + FlashRank `miniReranker_arabic_v1` (`~180ms` CPU) + LangGraph/PostgreSQL sliding window memory trimmer.
- **Real-Time SSE Search & Progressive Extraction:** `POST /v1/search/stream` (`sources` -> `form_fill` -> `token` -> `done`), client disconnect abort, keep-alive heartbeats, plus `POST /v1/erp/form-fill/resolve-leftover` & `POST /v1/erp/controls/resolve`.
- **PORE Video Deduplication & Ingestion State Machine:** `POST /v1/ingest/audio`, `GET /v1/ingest/status/{lesson_id}`, `POST /v1/admin/lessons/reference` (0s fast linking), reference-counted vector cleanup, adaptive quizzes/summaries, and Stripe-standard HMAC-SHA256 webhooks (`X-Signature-256`, `X-Timestamp`, 300s anti-replay) with Zero-Hop JWT Claims RBAC & OWASP BOLA protection.
- **Full Monitoring & CI/CD Stack:** Prometheus (`/metrics` TTFT/TPOT histograms + cache/refusal metrics), Alertmanager (`:9093`), Grafana (`:3001`), CPU-only PyTorch Docker build, Locust load testing (`tests/load/locustfile.py`), Ragas baseline (`0.92` Faithfulness, `0.86` Answer Relevancy), and GitHub Actions CI.

---

## 🏗️ Architecture

```
┌────────────────────────────────────────────────────────────────────────┐
│               DynamicPro ERP / DynamicProLearn Client                   │
│       (<lms-ai-copilot> Web Component + .NET 10 JWT & Webhooks)         │
└───────────────┬────────────────────────────────────────┬───────────────┘
                │ SSE / REST                             │ Webhooks (HMAC)
                ▼                                        ▼
┌────────────────────────────────────────────────────────────────────────┐
│                    FastAPI AI Engine (LMS_CO_Pilot)                    │
│                                                                        │
│  POST /v1/erp/chat/stream       POST /v1/erp/navigation/resolve        │
│  POST /v1/search[/stream]       POST /v1/erp/telemetry                 │
│  POST /v1/ingest/audio          GET  /metrics                          │
│        │                                │                              │
│        ▼                                ▼                              │
│  ┌────────────────────────────────────┐ ┌───────────────────────────┐  │
│  │ UnifiedChatService                 │ │ Ingestion & PORE Worker   │  │
│  │ • Static Prefix Caching            │ │ Whisper + Gemini Normalize│  │
│  │ • 821-Screen Fast-Path (<5ms RAM)  │ │ BGE-M3 + BM25 -> Qdrant   │  │
│  │ • Hybrid RAG (`search_lms_lessons`)│ └───────────────────────────┘  │
│  │ • Read-Only MCP Client (12 tools)  │                                │
│  └──────┬─────────────────────┬───────┘ ┌───────────────────────────┐  │
│         │                     │         │ Prometheus (:9090)        │  │
│         ▼                     ▼         │ Alertmanager (:9093)      │  │
│  ┌──────────────┐   ┌─────────────────┐ │ Grafana (:3001)           │  │
│  │ Qdrant 1.13  │   │ PostgreSQL 16   │ └───────────────────────────┘  │
│  │ Vectors +    │   │ Checkpoints +   │                                │
│  │ Cache + Nav  │   │ Audit + OAuth   │ ┌───────────────────────────┐  │
│  └──────────────┘   └─────────────────┘ │ JSONL Blackbox Telemetry  │  │
│                                         │ (logs/erp_sessions/*.jsonl)│ │
│                                         └───────────────────────────┘  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 API Endpoints (26 Documented Routes)

> [!NOTE]
> All core LMS `/v1/*` routes in `src/api/v1/router.py` are dual-prefixed under both `/v1/*` (canonical) and `/api/*` (legacy compatibility). `erp.py` (`/v1/erp/*`) and `speech.py` (`/v1/speech/*`) expose canonical `/v1/*` paths, and readiness is available at `/ready`, `/v1/ready`, and `/api/ready`.

| Method | Endpoint | Auth / Rate Limit | Description |
| :----: | :------- | :---------------: | :---------- |
| `POST` | `/v1/erp/chat/stream` | Optional JWT · `30/min` | Unified General Chat + Hybrid LMS RAG (`sources`) + 821-screen ERP Navigation (`nav_action`) SSE stream |
| `POST` | `/v1/erp/navigation/resolve` | Optional JWT · `60/min` | Deterministic 821-screen fast-path + Gemini reranker returning `go` / `ask` / `clarify` |
| `POST` | `/v1/erp/navigation/feedback` | JWT · `120/min` | Records `applied` / `rejected` navigation decisions into Qdrant + `erp_routing_audit` |
| `POST` | `/v1/erp/controls/resolve` | Optional JWT · `60/min` | Resolves `add_row` / `new_form` button roles against PostgreSQL fingerprint memory or Gemini |
| `POST` | `/v1/erp/form-fill/resolve-leftover` | `60/min` | Matches dynamically revealed cascading fields & dropdown options against extracted context |
| `POST` | `/v1/erp/telemetry` | `300/min` | Ingests browser `BROWSER.*` telemetry batches into unified rotating JSONL session logs |
| `POST` | `/v1/erp/agent/stream` | Open | Streams archived CDP visual agent execution steps via SSE |
| `POST` | `/v1/search` | JWT · `30/min` | Two-tier cached Hybrid RAG search with RBAC Qdrant vector filtering |
| `POST` | `/v1/search/stream` | JWT · `30/min` | Real-time SSE token streaming search with citations and `form_fill` extraction events |
| `POST` | `/v1/search/feedback` | JWT · `30/min` | Idempotent thumbs up/down feedback persistence with 24h deduplication & metrics |
| `GET` | `/v1/admin/feedback` | JWT Admin/Teacher · `60/min` | Tenant-isolated feedback analytics & Ragas evaluation export (`?format=ragas`) |
| `POST` | `/v1/admin/cache/clear` | JWT Admin · `10/min` | Purges Tier-1 Exact LRU Cache and Tier-2 Qdrant Semantic Cache |
| `POST` | `/v1/ingest/audio` | JWT Admin · `5/min` | Starts asynchronous YouTube/audio → Whisper → Qdrant ingestion pipeline |
| `GET` | `/v1/ingest/events/{session_id}` | SSE | Real-time ingestion progress event stream |
| `GET` | `/v1/ingest/status/{lesson_id}` | Public / Token · `60/min` | Live lesson ingestion state (`None` / `Processing` / `Completed`) & chunk count |
| `POST` | `/v1/webhooks/lesson-updated` | HMAC-SHA256 · `60/min` | Re-indexes or unlinks lesson vectors on LMS changes with per-lesson lock & anti-replay |
| `POST` | `/v1/admin/lessons/reference` | JWT Admin · `10/min` | PORE 0s fast-path link from an existing indexed video to a new lesson |
| `POST` | `/v1/admin/sync-failed` | JWT Admin · `5/min` | Batch reconciliation for delayed/failed lesson syncs (`202 Accepted`) |
| `GET` | `/v1/lessons/{lesson_id}` | JWT (BOLA) · `20/min` | Retrieves processed lesson checkpoints scoped to entitled user/tenant |
| `POST` | `/v1/admin/lessons/{lesson_id}/generate-quiz` | JWT Admin · `10/min` | Adaptive MCQ generation (`min(num_questions, len(chunks))`) from Qdrant vectors |
| `POST` | `/v1/admin/lessons/{lesson_id}/generate-summary` | JWT Admin · `10/min` | Hierarchical pyramid lesson summary generation with mandatory `overview` |
| `POST` | `/v1/speech/evaluate-quality` | JWT Admin · `10/min` | Computes Arabic ASR WER/CER transcription quality metrics |
| `POST` | `/v1/speech/tafqit` | `20/min` | Converts numeric values into MSA Arabic text (Tafqit) |
| `GET` | `/health` | Public | Lightweight service liveness check |
| `GET` | `/ready` (`/v1/ready`, `/api/ready`) | Public | Readiness probe verifying model warmup, DB, and Qdrant pool health |
| `GET` | `/metrics` | Prometheus | Exposes TTFT/TPOT histograms, cache ratios, and guardrail counters |

### Unified Chat SSE Event Contract (`POST /v1/erp/chat/stream`)

```text
event: tool_start   -> {"tool": "navigate_erp_screen", "args": {"target_screen": "فواتير المبيعات"}}
event: tool_end     -> {"tool": "navigate_erp_screen", "status": "ok", "duration_ms": 33.48}
event: nav_action   -> {"decision": "go"|"ask"|"clarify", "status": "navigated"|"needs_user_choice"|"not_found", "pageId": 244, "screen": "فواتير المبيعات", "candidates": [...]}
event: sources      -> {"sources": [...]}   (emitted at turn end ONLY when substantive positive RAG citations exist)
event: token        -> {"text": "..."}
event: done         -> {"trace_id": "...", "thread_id": "...", "mcp_enabled": false, "provider": "google", "model": "gemini-3.5-flash-lite"}
```

---

## 📊 Performance & Telemetry

> *Measured on CPU-only local infrastructure & live unified ERP sessions (`logs/erp_sessions/`)*

| Stage | Latency | Notes |
| :---- | :-----: | :---- |
| **Intent Router & Security Guardrails** | **`< 0.05 ms`** | Heuristic regex & dialect jailbreak block; zero vector/LLM cost |
| **Tier-1 Exact Cache Hit (In-Memory LRU)** | **`< 1 ms`** | SHA-256 4D lookup (`company:dept:role:query`) |
| **821-Screen Nav Fast-Path** | **`< 5 ms` RAM (`33–41 ms` tool)** | Deterministic catalog + lexical `go`/`ask`/`clarify` across 821 screens (`0` secondary LLM calls) |
| **Tier-2 Semantic Cache Hit (Qdrant)** | `~5–25 ms` | Vector cosine similarity lookup (`>= 0.95`) |
| **Search Streaming TTFT** | `< 300 ms` | Citation-first SSE stream start |
| **FlashRank ONNX Reranker** | `~180 ms` | Quantized `miniReranker_arabic_v1` CPU cross-encoder |
| **BGE-M3 Embedding** | `~360–440 ms` | Dense + Sparse dual concurrent representation |
| **Gemini 3.5 Flash-Lite Generation** | `~2.1–5.0 s` | Grounded Arabic generation with automatic `503`/`429` model fallback |

---

## 🛠️ Tech Stack

| Layer | Technology | Role |
| :---- | :--------- | :--- |
| **API & Async Server** | FastAPI 0.115 + Uvicorn | Async SSE & REST gateway |
| **LLM & MCP Orchestration** | LangChain (`langchain-core`, `langchain-mcp-adapters`), `mcp`, LangGraph | Tool calling, multi-provider routing (`google` / `groq` / `anthropic`), Streamable HTTP MCP |
| **Vector DB & Decision Store** | Qdrant 1.13.2 (`learning_content`, `semantic_cache`, `erp_decisions`) | Hybrid RRF search, semantic cache, verified routing memory |
| **Dense / Sparse / Rerank** | BAAI `bge-m3`, BM25, FlashRank (`miniReranker_arabic_v1` ONNX) | Bilingual Arabic retrieval & CPU rescoring |
| **State & Encrypted Auth DB** | PostgreSQL 16 (`asyncpg`) + Fernet (`cryptography`) | LangGraph checkpoints, feedback analytics, routing audit, encrypted MCP OAuth/PKCE |
| **Audio Transcription** | OpenAI Whisper + Gemini 3.5 Flash-Lite | Speech-to-text & Arabic CODA/MSA cleanup |
| **Observability & Load** | Prometheus v2.54.1, Alertmanager v0.27.0, Grafana v11.2.0, `structlog`, Locust, Ragas v0.4+ | `/metrics`, alerts, rotating JSONL blackbox, load & faithfulness eval |

---

## ⚡ Quick Start & Environment Variables

```powershell
# 1. Clone and enter project
git clone <repo-url>
cd LMS_CO_Pilot

# 2. Configure environment (never commit real API keys or secrets)
cp .env.example .env

# 3. Start PostgreSQL, Qdrant, Prometheus & Grafana
docker compose up -d db qdrant prometheus grafana

# 4. Run unit test suite (150 tests passing)
uv run pytest tests/unit/ -v

# 5. Start development server
uv run uvicorn src.main:app --port 8000 --reload
```

### Core Environment Variables (`src/core/config.py`)

| Variable | Default / Required | Description |
| :------- | :----------------: | :---------- |
| `GEMINI_API_KEY`, `GROQ_API_KEY` | ✅ Required | LLM provider keys loaded strictly from environment |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Unified default Google Gemini model across services |
| `CHAT_LLM_PROVIDER` / `CHAT_LLM_MODEL` | `google` / `""` | Unified Chat provider (`google` \| `groq` \| `anthropic`) and optional model override |
| `CHAT_PROMPT_CACHE_ENABLED` | `True` | Enables Anthropic `cache_control` and static system prompt prefix caching |
| `ANTHROPIC_API_KEY` | ⚙️ Optional | Required when switching `CHAT_LLM_PROVIDER=anthropic` |
| `MCP_ENABLED` | `False` | Enables live Dynamic Pro MCP read-only/knowledge tools in `/v1/erp/chat/stream` |
| `MCP_BASE_URL` | `http://localhost:8080/mcp` | Streamable HTTP endpoint for Dynamic Pro MCP server |
| `MCP_OAUTH_CLIENT_ID` / `MCP_OAUTH_REDIRECT_URI` | ⚙️ Optional | OAuth 2.0 + PKCE client configuration for per-user MCP authorization |
| `MCP_TOKEN_ENCRYPTION_KEY` | ⚙️ Required if MCP OAuth used | Fernet key used by `oauth_store.py` (fail-closed if empty/invalid) |
| `MCP_READ_PAGE_MAX_CHARS` | `12000` | Safety truncation ceiling on `read_page` tool payloads |
| `ERP_DECISION_MEMORY_ENABLED` | `True` | Enables Qdrant `erp_decisions` (`min_score=0.92`, `ttl=90d`) + Postgres routing audit |
| `DATABASE_URL` | `postgresql://.../lms_co_pilot` | PostgreSQL connection string (asyncpg) |
| `QDRANT_URL` | `http://localhost:6333` | Qdrant server URL |
| `JWT_SECRET`, `SERVICE_TOKEN`, `LMS_WEBHOOK_SECRET`, `LMS_BASE_URL` | ✅ Required | `.NET 10` cross-service authentication & HMAC webhook configuration |
| `SEMANTIC_CACHE_THRESHOLD` / `QDRANT_SEARCH_CANDIDATES_LIMIT` | `0.95` / `5` | Vector cache hit threshold & Reranker candidate pool size |

---

## 🧪 Testing & Quality Assurance

Verified locally on 2026-11-22: **`pytest tests/unit/` — `150 passed in 88.43s`** across **24 unit test modules** (plus 4 top-level test suites, 5 integration suites, and Locust load testing):

```powershell
# Run full unit suite (150 tests)
.\.venv\Scripts\pytest.exe tests/unit/ -v

# Run full suite (requires Docker Postgres + Qdrant for integration suites)
uv run pytest tests/ -v

# Simulate multi-user load
uv run locust -f tests/load/locustfile.py --headless -u 10 -r 2 --run-time 1m
```

| Test Module | Coverage Scope | Status |
| :---------- | :------------- | :----: |
| `tests/unit/test_general_chat_service.py` | Multi-provider factory, SSE events, prefix caching, 503 fallback, No-MCP guard, MCP-aware `search_lms_lessons`, history-bleed & Arabic anaphora guards | ✅ Passed |
| `tests/unit/test_erp_endpoints.py` | Tri-state routing (`go`/`ask`/`clarify`), 821-screen module enrichment, colliding `screen_key`, payment/receipt voucher synonyms, leftover fields, telemetry | ✅ Passed |
| `tests/unit/test_forms_resolution.py` | `244`/`289` strict resolution, `CORE_PRIMARY_SCREEN_ALLOWLIST_NORM` contract, 121 `screen_key` collision priority | ✅ Passed |
| `tests/unit/test_mcp_client_factory.py` & `test_mcp_oauth_store.py` | Read-only 12-tool allowlist, 4 mutation tool blocks, `read_page` truncation, Fernet per-tenant OAuth/PKCE isolation | ✅ Passed |
| `tests/unit/test_session_telemetry_hierarchical.py` | Unified JSONL session writing, `trace_id` correlation, secret redaction | ✅ Passed |
| `tests/unit/test_citations_and_sources.py` & `test_rag_prompt.py` | Timestamp formatting, negative RAG suppression, comparative prompt rules | ✅ Passed |
| `tests/unit/test_webhook_security.py` & `test_zero_hop_rbac.py` | HMAC-SHA256 anti-replay signatures, Zero-Hop Admin RBAC & BOLA checks | ✅ Passed |
| `tests/unit/test_process_once_reference.py` & `test_multi_lesson_search.py` | PORE 0s deduplication, `asyncio.gather` linking, multi-lesson `MatchAny` filtering | ✅ Passed |
| `tests/unit/test_ingest_status.py`, `test_filter_scoping.py`, `test_dotnet_compatibility.py`, `test_memory_trimmer.py`, `test_metrics.py`, `test_extraction_prompts.py`, `test_forms_catalog.py`, `test_generic_*.py`, `test_agentic_stepper_modular_facade.py`, `test_cdp_modular_facade.py` | Ingestion state machine, .NET DTO compatibility, token trimmer, Prometheus collectors, Purchases Wave 3 extraction, catalog & facades | ✅ Passed |
| `tests/test_fast_ingress.py`, `tests/test_search_stream_and_feedback.py`, `tests/integration/*` | End-to-end cache, guardrails, RBAC, webhooks, SSE search & feedback | CI Gate |

---

## 🗺️ Roadmap & Chronicle Status

- [x] Milestones **M01–M11**: Hybrid RAG, ONNX Reranker, Two-Tier Cache, Guardrails, Streaming SSE, Feedback DB, Alertmanager 9093, Canonical Contract v3.0.0, PORE, Autonomous Nav & Form Fill
- [x] Milestone **M12**: ERP Purchases v2.5.0 Waves 1–3 (`ProjectID`, `SafeAccounId`, `POPaidCurrancy`) & Unified JSONL Telemetry ([M12 Dossier](docs/chronicle/milestones/M12_erp_purchases_v250_waves.md))
- [x] Milestone **M13 (Part A — Code Ready)**: MCP Client Foundation (`oauth_store.py`, 12 read-only tools, 4 blocked mutation tools), Unified `/v1/erp/chat/stream` + static prefix caching, Universal 821-screen deterministic nav fast-path, 121 `screen_key` collision resolution, payment/receipt voucher synonyms, history-bleed & Arabic pronoun guards ([M13 Dossier](docs/chronicle/milestones/M13_mcp_foundation_and_unified_chat.md))
- [ ] Milestone **M13 (Cutover & Eval)**: Connect live Dynamic Pro `.NET 9` Streamable HTTP MCP (`MCP_ENABLED=True` on `/c/<code>/mcp`) & benchmark 50-question evaluation (`tests/eval/mcp_eval_set.jsonl`)
- [ ] PDF ingestion via Marker / MinerU
- [ ] Multi-pod deployment with PostgreSQL lease table or Redis lock

---

## 🧠 Agent System

This repository ships with a workspace **Antigravity agent system** (`.agents/`):

| Component | Purpose |
| :-------- | :------ |
| `skills/sync-docs` | Dual-repo SSOT synchronization across `README.md`, `ERP_COPILOT_ROADMAP.md`, and `docs/chronicle/` |
| `skills/production-code-audit` | Comprehensive pre-production security, performance, and config audit |
| `skills/search-pipeline-linter` | Unified diagnostic checks for Hybrid RAG pipeline traces & Qdrant status |
| `skills/service-bootstrapper` | Scaffolds new FastAPI singleton services following `session.py` & `structlog` conventions |
| `skills/arabic-assistant` | Arabic technical explainer & `text_msa` / hallucination QA auditor |
| `skills/project-chronicle` & `skills/readme-updater` | Milestone dossiers (`docs/chronicle/`) and portfolio documentation maintenance |
| `skills/architectural-code-refactorer` | SOLID / Facade audits and modular refactoring |
| `rules/` & `hooks/` | Always-active Python typing, async safety, Qdrant schema rules & git hooks |

---

## 👨‍💻 Author

**Mazen Darweesh** — Backend & AI Engineer  
Building production AI systems at the intersection of Arabic NLP, vector search, and LLM orchestration.

---

*Last synced via `/sync-docs` — 2026-11-22 (`e04c0ac`)*
