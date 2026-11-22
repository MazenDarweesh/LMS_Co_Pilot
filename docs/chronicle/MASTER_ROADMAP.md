---
last_synced_commit: "e04c0ac"
last_updated: "2026-11-22T12:40:00+02:00"
active_milestone: "M13"
total_milestones: 13
completed_milestones: 12
---

# 🗺️ LMS AI Co-Pilot: Master Roadmap & Architectural Chronicle

> **Executive Overview:** This living chronicle records the end-to-end evolution of the **LMS AI Co-Pilot** — a production-grade Generative AI, Unified ERP Chat, Navigation, and RAG engine built for ERP and e-learning platforms. Rather than echoing raw git logs, this document tracks the **architectural tensions, trade-offs, proof of verification, and milestone progression** from Day 1 to production readiness.

---

## 📊 Milestone Progression & Historical Ledger

| ID | Milestone Name | Status | Date Range | Primary Deliverables | Detail Dossier |
| :---: | :--- | :---: | :---: | :--- | :---: |
| **M01** | Audio Ingestion & Dialect Normalization | ✅ COMPLETED | 2026-09-01 -> 2026-09-03 | Whisper + Gemini Flash CODA Normalizer | [M01 Dossier](milestones/M01_audio_ingestion.md) |
| **M02** | Two-Stage Hybrid Search & Reranking | ✅ COMPLETED | 2026-09-04 -> 2026-09-06 | BGE-M3 + BM25 RRF & FlashRank ONNX | [M02 Dossier](milestones/M02_hybrid_search_rerank.md) |
| **M03** | Multi-Tenant Semantic Cache & RBAC | ✅ COMPLETED | 2026-09-06 -> 2026-09-07 | Cosine >= 0.95 Cache + Tenant Isolation | [M03 Dossier](milestones/M03_tenant_cache_security.md) |
| **M04** | Telemetry, CI/CD & Quantitative Eval | ✅ COMPLETED | 2026-09-07 -> 2026-09-09 | Prometheus, Grafana, Locust & Ragas (92%) | [M04 Dossier](milestones/M04_observability_ragas_eval.md) |
| **M05** | Enterprise ERP Bridge, BOLA & Fast Ingress | ✅ COMPLETED | 2026-09-10 -> 2026-09-13 | JWT Bridge + BOLA Defense + 2-Tier Caching & Locks | [M05 Dossier](milestones/M05_enterprise_lms_agents.md) |
| **M06** | Real-Time Streaming Search & Feedback | ✅ COMPLETED | 2026-09-13 -> 2026-09-13 | SSE Streaming (<300ms TTFT) + Feedback Engine + ADR-14 | [M06 Dossier](milestones/M06_streaming_feedback_guardrails.md) |
| **M07** | Production Telemetry & SLA Alerting | ✅ COMPLETED | 2026-09-13 -> 2026-09-14 | TTFT/TPOT, Guardrail Refusals, Prometheus Alerts, Feedback DB | [M07 Dossier](milestones/M07_observability_alerting_feedback_persistence.md) |
| **M08** | Canonical Integration Contract v3.0.0 & Pre-Production Hardening | ✅ COMPLETED | 2026-09-14 -> 2026-09-14 | Dual-Route Multiplexing (/v1 & /api), DTO Alignment, Alertmanager 9093, OWASP Headers & Finally Disk Cleanup | [M08 Dossier](milestones/M08_canonical_contract_hardening.md) |
| **M09** | AI Ingestion Lifecycle State Machine & Resilient Auth | ✅ COMPLETED | 2026-09-18 -> 2026-09-20 | Lifecycle States (None->Queued->Processing->Completed/Failed), HMAC-SHA256 Webhooks, Zero-Hop Claims RBAC, Status API, Adaptive Quizzes & Resilient JWT | [M09 Dossier](milestones/M09_ai_lifecycle_adaptive_content.md) |
| **M10** | Process Once Reference & Multi-Lesson Search | ✅ COMPLETED | 2026-09-21 -> 2026-09-29 | Deduplication (0s Fast Path), asyncio.gather, Reference-Counting Deletion, Cross-Module Multi-Lesson Search, Comparative Prompting & ERP CORS | [M10 Dossier](milestones/M10_process_once_reference_and_multi_lesson.md) |
| **M11** | Autonomous ERP Agent Navigation & Progressive Form-Fill | ✅ COMPLETED | 2026-10-06 -> 2026-10-12 | Intent Navigation (go/ask/clarify) + Cascading Form Fill + SSE Grid Streaming | [M11 Dossier](milestones/M11_autonomous_erp_navigation_form_filling.md) |
| **M12** | ERP Purchases v2.5.0 Waves (1–3) & Unified JSONL Telemetry | ✅ COMPLETED | 2026-10-13 -> 2026-11-16 | Strict Entity Resolver/Executor (`ProjectID`, `SafeAccounId`, `POPaidCurrancy` — `22 passed` backend, `108/108` Karma, POIDs `13777–13780`), JSONL Blackbox | [M12 Dossier](milestones/M12_erp_purchases_v250_waves.md) |
| **M13** | Dynamic Pro MCP Foundation, Unified Chat & 821-Screen Nav | ⏳ IN PROGRESS (Code Complete; Live MCP Cutover Pending) | 2026-11-17 -> Present | `ErpSso` + `jti` (`9/9 SecurityTests`), Encrypted MCP OAuth + 12 Read-Only Tools, `/v1/erp/chat/stream` + Prefix Cache + 503 Fallback, `<5ms` 821-Screen Fast-Path, `121` Key Collisions Fixed, `676.3 KB` Bundle (`150` Unit Tests Passed) | [M13 Dossier](milestones/M13_mcp_foundation_and_unified_chat.md) |

```text
📊 Overall Project Milestones Progress:
┌──────────────────────────┬──────────┬─────────────┬────────────────────────┐
│ Metric                   │ Value    │ Target      │ Visual Bar             │
├──────────────────────────┼──────────┼─────────────┼────────────────────────┤
│ Milestones Complete      │ 12 / 13  │ 13 (Active) │ [██████████████████░░] │ 92.3%
│ Backend Unit Tests       │ 150 pass │ 100% pass   │ [████████████████████] │ Verified
│ .NET SecurityTests       │ 9 / 9    │ 100% pass   │ [████████████████████] │ Verified
│ 821-Screen Nav Fast-Path │ < 5ms    │ <= 50ms     │ [████████████████████] │ Production
│ Element Bundle Size      │ 676.3 KB │ <= 800 KB   │ [█████████████████░░░] │ Production
│ Ragas Faithfulness       │ 0.92     │ >= 0.80     │ [██████████████████░░] │ Passed
└──────────────────────────┴──────────┴─────────────┴────────────────────────┘
```

---

## 🎯 Milestone Deliverables (M13 In Progress — Code Complete)

* **Phase 0 ERP SSO Isolation (`DynamicProLearn`):** Dedicated `ErpSsoSettings` (`Issuer="ERPSystemAPI"`, `Audience="DynamicProLearn"`, 5-min lifetime) + one-time `jti` replay protection (`IMemoryCache`), verified by `tests/LearnDynamicPro.SecurityTests` (`9/9 Passed`).
* **Streamable HTTP MCP Client Foundation (`src/services/erp_copilot/mcp/`):** Fernet-encrypted per-`(tenant_id, user_id)` OAuth + PKCE tables in PostgreSQL (`oauth_store.py`), 12-tool read-only/knowledge allowlist (`client_factory.py`), hard block on 4 mutation tools (`commit_*`, `restore_word_template`), `12,000`-char `read_page` cap, and strict No-MCP honesty guard (`MCP_ENABLED=False`).
* **Unified General Chat Engine (`POST /v1/erp/chat/stream`):** Multi-provider factory (`google` / `groq` / `anthropic`), static `SystemMessage` prefix caching + Anthropic `ephemeral` breakpoints, automatic `503`/`429` fallback, 1-round pure navigation replies, deferred negative-RAG source suppression, MCP-aware `search_lms_lessons` description, LLM history-bleed guard, and Arabic pronoun/anaphora fallback (`_extract_last_substantive_turn`).
* **Universal 821-Screen Deterministic Nav Fast-Path & Widget Hardening:** `forms_catalog_service.py` resolves all 121 colliding `screen_key` entries by primary module priority (`Sales Types` -> `244` never `6055`); `erp_service.py` adds `302`/`303` payment/receipt voucher synonyms and tightens `bilingual_bonus`; `nav-candidate-scanner.ts` prioritizes `bridge.listScreens()` over `.dp-hdr__tab` tabs and ignores synthetic `screen-<id>` placeholders. Element bundle slimmed to **`676.3 KB`**.
* **Verification:** **`150 passed in 88.43s`** (`pytest tests/unit/`), **`19 / 19 SUCCESS`** targeted Karma nav+chat specs, **`tsc` Exit `0`**, **`9 / 9`** `.NET` SecurityTests, and live log verification (`session_20261119_155539_4j7m.jsonl`).

---

## 🎯 Milestone Deliverables (M12 Completed)

* **Purchases v2.5.0 Waves 1–3 (`DynamicProLearn` + `LMS_CO_Pilot`):** Strict Arabic entity resolution, safe header sequence (`POSetting -> CurrancyID -> SupplierID -> StoreID -> ProjectID -> SafeAccounId`), and Wave 3 `POPaidCurrancy` cash/partial/over-payment settlement verified live (`POIDs 13777–13780`) before archiving DOM/v250 automation in favor of MCP Option B-Lite.
* **Unified Blackbox JSONL Telemetry (`POST /v1/erp/telemetry`):** Correlates browser `BROWSER.*` and backend events by `trace_id` inside rotating JSONL logs with secret scrubbing.

---

## 🎯 Milestone Deliverables (M11 Completed)

* **Autonomous ERP Navigation Engine (`POST /v1/erp/navigation/resolve`):** Agentic screen destination resolver combining candidate fuzzy lexical pre-filtering with Gemini structured reranking. Evaluates deterministic decision thresholds (`ERP_NAV_GO_THRESHOLD = 0.80`, `GAP = 0.20`, `CLARIFY = 0.30`) to output tri-state decisions: `go` for instant screen navigation, `ask` for disambiguating between top 2-3 screens with user-friendly reasons, and `clarify` for ambiguous or off-topic prompts. Enforces strict anti-hallucination ID boundaries.
* **Progressive Cascading Leftover Form-Fill (`POST /v1/erp/form-fill/resolve-leftover`):** Progressive resolution engine matching newly exposed dynamic fields against previously extracted AI context and original user message. Skips disabled/read-only inputs and enforces strict options list verification, safely diverting unknown values to `ask_user` rather than corrupting ERP state.
* **Real-Time AI Form & Table Grid Streaming (`event: form_fill` in `POST /v1/search/stream`):** Integrated early extraction heuristic and LLM fallback into SSE stream. Emits structured `event: form_fill` with scalar `fields` and multi-row table line items (`rows`) ahead of answer tokens, with cash shorthand (`$TOTAL`) heuristics and cache bypass capability for instant Angular UI form rendering.
* **Docker Packaging & PyTorch CPU-Only Footprint Optimization:** Streamlined Docker container leveraging PyTorch CPU-only wheels (`--extra-index-url https://download.pytorch.org/whl/cpu`), eliminating GPU dependencies, trimming container footprint, and routing via the external shared bridge `lms-network`.

---

## 🎯 Milestone Deliverables (M10 Completed)

* **"Process Once, Reference Everywhere" Deduplication Engine:** Canonical video hashing (`vid::{video_id}::chunk::{i}`) eliminating duplicate Whisper transcription and BGE-M3 embedding across courses. Reused disk checkpoints (`vid_{key}_chunk_{i}.json`) prevent redundant compute.
* **0-Second Fast Path Linking (ADR-24):** Instant linking of pre-indexed videos to new modules in **0 seconds**, notifying .NET via asynchronous webhook callback without re-processing audio.
* **Concurrent Multi-Module Qdrant Linking:** Accelerated Qdrant point array payload updates via `asyncio.gather`, cutting multi-chunk linking latency from ~300ms to `<15ms`.
* **Reference-Counting Aware Deletion:** In `delete_by_lesson_id`, safely unlinks lesson references from shared video points and only drops physical vectors when all referencing lessons are deleted (ref count = 0).
* **Cross-Module Multi-Lesson Search & Scoping:** Extended `SearchRequest` with `lesson_ids: list[str]` and `MatchAny` Qdrant filtering across both single and multi-reference array fields. Deterministic `scope_fingerprint` cache partitioning with `sorted(lesson_ids)`.
* **Comparative RAG System Prompting:** Injected dynamic cross-lesson comparative guidance into `RAG_SYSTEM_PROMPT` with strict citation bounds when `is_multi_lesson=True`.
* **Production Deployment & CORS Hardening:** Native HTTP healthcheck probe in Dockerfile, FastAPI `BackgroundTasks` lifecycle bindings for .NET status callbacks, and permissive CORS (`allow_origins=["*"]`) for ERP Web Component integration.

---

## 🎯 Milestone Deliverables (M09 Completed)

* **Video AI Ingestion Lifecycle State Machine:** 5-state asynchronous lifecycle (`None` ➔ `Queued` ➔ `Processing` ➔ `Completed` / `Failed`) with per-lesson `asyncio.Lock` serialization, orchestrating audio ingestion, Whisper transcription, Gemini normalization, and Qdrant upserts.
* **Dual-Synchronization Protocol (Push Webhook + Fallback Status API):** Real-time webhook notification dispatched to .NET (`POST /api/internal/lessons/{lessonId}/ai-status`), alongside a stateless query endpoint (`GET /v1/ingest/status/{lesson_id}` and `/api/ingest/status/{lesson_id}`) returning live Qdrant chunk counts and active lock states.
* **Stripe-Standard HMAC-SHA256 Webhook Security (ADR-21):** Replaced static service tokens with digital signatures calculated over raw UTF-8 binary bytes (`timestamp + "." + raw_body`). Enforced constant-time comparisons (`hmac.compare_digest`) and a strict 300-second anti-replay window.
* **Zero-Hop Claims RBAC & Resilient Ingress (ADR-22):** Direct extraction of `company_id` and `department_id` from JWT claims. Admins bypass LMS internal permission network calls (0ms hop); students gracefully fall back to claims-based tenant isolation if LMS permissions service is unreachable, eliminating 503 errors and saving 20-40ms on search.
* **Adaptive Quiz Content Generation & Grounding (ADR-18):** Bound MCQ quiz generation to `actual_k = min(num_questions, len(chunks))` to prevent hallucinations on short video lessons, paired with structured `404 Not Found` responses on uningested content.
* **Resilient Cross-Stack JWT Claim Ingress (ADR-20):** Defensive fallback in `AuthService` handling optional `company_id` claims for SuperAdmins and cross-framework claim aliases without bypassing cryptographic signature checks.

---

## 🎯 Milestone Deliverables (M08 Completed)

* **Canonical LMS Integration Contract v3.0.0:** Frozen contract standard aligning Python AI Co-Pilot with .NET 10 Core backend (`DynamicProLearn`). Full bidirectional schema agreement across 8 endpoints and 2 webhooks.
* **Dual-Prefix Multiplexing Router:** Seamless zero-downtime routing supporting both `/v1/*` and `/api/*` prefixes via FastAPI multi-include (`src/api/v1/router.py`), preventing routing collisions with .NET client conventions.
* **Alertmanager SLA Incident Dispatch (Port 9093):** Integrated Prometheus Alertmanager (`docker-compose.yml` + `monitoring/alertmanager.yml`) with automated webhook routing, deduplication, and dead man's switch.
* **Defensive Resource Management (Finally Cleanup):** Hardened `PipelineOrchestrator` with guaranteed temp audio disk deletion in `finally:` blocks, eliminating container inode/storage exhaustion.
* **Production Security & OWASP Hardening:** Injected standard security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `X-XSS-Protection`) in `CorrelationMiddleware`, and fixed UTC timezone deprecation.

---

## 🎯 Milestone Deliverables (M07 Completed)

* **Asynchronous PostgreSQL Feedback Persistence:** Non-blocking storage via FastAPI `BackgroundTasks` (<15ms response) with composite unique constraint `(user_id, query_hash, answer_hash)` enabling vote updates without collisions.
* **Granular SSE Streaming Telemetry (TTFT & TPOT):** Live Prometheus histograms tracking Time to First Token (`lms_ttft_seconds`) and Time Per Output Token (`lms_tpot_seconds`) across SSE streams.
* **Automated SLA Alerting Engine (ADR-17):** Mounted declarative Prometheus alerting rules (`monitoring/alerts.yml`) monitoring 5xx error rates, P95 search latency, guardrail refusal spikes, and cache hit ratios.
* **Continuous Offline Drift Evaluation Strategy (ADR-16):** Decoupled weekly evaluation pipeline using Ragas on negative feedback extracts (`GET /v1/admin/feedback?format=ragas`), eliminating expensive real-time LLM judging.

---

## 🔗 Cross-Document Living Suite

This master chronicle is strictly coupled with:

1. **GitHub Showcase:** [`README.md`](../../README.md)
2. **Career & Technical Interview Playbook:** [`docs/INTERVIEW_PORTFOLIO_MASTER_GUIDE.md`](../INTERVIEW_PORTFOLIO_MASTER_GUIDE.md)
3. **Active Wave Execution Checklist (SSOT):** [`DynamicProLearn/docs/ERP_COPILOT_ROADMAP.md`](file:///e:/Mazen/DynamicProLearn/docs/ERP_COPILOT_ROADMAP.md)
