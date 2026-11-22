# Milestone 13: Dynamic Pro MCP Foundation, Unified General Chat & 821-Screen Navigation

**Date Range:** 2026-11-17 -> Present  
**Status:** ⏳ IN PROGRESS (Phase 0 Security, MCP Client Foundation, Unified Chat & 821-Screen Nav Complete; Live MCP Cutover & 50-Q Eval Pending)  
**Repositories:** `LMS_CO_Pilot` (`feat/general-chat-stream`, `e04c0ac`) + `DynamicProLearn` (`feat/copilot-general-chat-ui`, `bde4627`)

---

## 1. The Core Tension
1. **Fragile DOM Form-Fill Scaling vs. MCP Read/Knowledge Standard (`Option B-Lite`):** Scaling DOM scraping across 821 ERP screens carried high maintenance and mutation risk. Switching live data/reporting/how-to operations to Dynamic Pro `.NET 9` Streamable HTTP MCP (`client_factory.py`, `oauth_store.py`) while restricting `window.DynamicERP` to navigation preserves safety (hard-blocking `commit_*` mutations) while keeping write execution anchored behind explicit UI confirmation.
2. **LLM Hallucinations & Multi-Turn UX Friction:** Live video sessions (`session_20261119_152013_3kda.jsonl`, `session_20261119_155539_4j7m.jsonl`) uncovered real production edge cases:
   - Stale post-refresh `screen-<id>` placeholders without titles skipped first-turn navigation.
   - Open header tabs (`.dp-hdr__tab`) emitted `"Sales Types"` before catalog entries, hiding numeric ID `244` (`فواتير المبيعات`) and colliding across 121 duplicate `screen_key` entries (e.g., `6055` «التعاقدات» in `الانظمة المتخصصة`).
   - Gemini conversation bleed turned generic `"الفواتير"` queries into `"فاتورة المبيعات"`, failed `"افتحها"` pronoun follow-ups (`"افتحها"` literal echo or jumping back to `"الإذون"`), and risked double-calling slow secondary LLMs or emitting empty/negative citation cards.

---

## 2. Decisions & Architecture
1. **Phase 0 ERP SSO & Security (`DynamicProLearn` Commits `aa7a00f`, `8dc27fd`):**
   - Isolated `ErpSsoSettings` (`Issuer="ERPSystemAPI"`, `Audience="DynamicProLearn"`, 5-minute max lifetime) with one-time `jti` replay protection (`IMemoryCache`), removed hardcoded Docker Compose secrets, and added `tests/LearnDynamicPro.SecurityTests` (`9/9 passed`).
2. **Streamable HTTP MCP Client Foundation (`LMS_CO_Pilot` Commits `431de75`, `a11c410`, `38eb528`):**
   - Fernet-encrypted per-`(tenant_id, user_id)` OAuth & PKCE tables (`mcp_oauth_tokens`, `mcp_oauth_pkce_states`) failing closed when `MCP_TOKEN_ENCRYPTION_KEY` is invalid.
   - Strict 12-tool read-only allowlist (`DEFAULT_READONLY_TOOL_ALLOWLIST`), defense-in-depth hard block on 4 mutation tools (`BLOCKED_MUTATION_TOOLS`), `12,000`-char `read_page` cap, No-MCP honesty guard when `MCP_ENABLED=False`, and dynamic MCP-aware `search_lms_lessons` description.
3. **Unified Chat Orchestrator (`LMS_CO_Pilot` Commits `e4b1222`, `b3967db`, `1dac545`, `f7fb94d`, `3888e86`, `e04c0ac`):**
   - Added `POST /v1/erp/chat/stream` with multi-provider routing (`google` / `groq` / `anthropic`), static `SystemMessage` prefix caching + Anthropic `cache_control`, `503`/`429` automatic fallback, 1-round pure navigation replies, deferred negative-RAG source suppression, and `_extract_last_substantive_turn` + `_resolve_effective_nav_query` for LLM history-bleed & Arabic anaphora (`افتحها`) resolution.
4. **Universal 821-Screen Deterministic Nav Fast-Path (`LMS_CO_Pilot` + `DynamicProLearn` Commits `bc80cc5`, `a443b1d`, `9cdf32d`, `bde4627`):**
   - `forms_catalog_service.py` resolves all 121 `screen_key` collisions deterministically via primary module & allowlist priority (`SSOT` shared with `erp_service.py`).
   - Added bilingual synonyms for `payment_voucher` (`302: اذن صرف نقدية / شيك`) and `receipt_voucher` (`303: اذن استلام نقدية /  شيك`), tightened `bilingual_bonus`, and prioritized `bridge.listScreens()` before DOM while skipping open header tabs (`.dp-hdr__tab`) in `nav-candidate-scanner.ts`.
5. **Slim Element UI & Voice UX (`DynamicProLearn` Commits `bacb30b`, `33ee91a`, `0f471dc`, `13c900f`, `2c7096c`):**
   - Modernized unified chat UI, Egyptian Arabic Web Speech API (`ar-EG`), retried turn bottom-append with smooth scroll focus, archived legacy DOM/v250 UI, and trimmed `lms-copilot.bundle.js` to **`676.3 KB`**.

---

## 3. Verification Proof (Synced 2026-11-22)
- **Backend (`LMS_CO_Pilot`):**
  - `pytest tests/unit/`: **`150 passed in 88.43s`** (including `test_general_chat_service.py`, `test_erp_endpoints.py`, `test_forms_resolution.py`, `test_mcp_client_factory.py`, `test_mcp_oauth_store.py`).
- **Frontend & .NET (`DynamicProLearn`):**
  - `dotnet test LearnDynamicPro.sln`: **`9 / 9 Passed`** (`LearnDynamicPro.SecurityTests`).
  - `tsc -p tsconfig.element.json --noEmit` & `tsc -p tsconfig.spec.json --noEmit`: Exit `0`.
  - Karma (`erp-navigator.service.spec.ts` + `copilot-chat-general-chat.component.spec.ts`): **`19 / 19 SUCCESS`** (`0.684s`).
  - Element bundle build (`npm run build:element`): **`676.3 KB`** (`692,575 bytes`) at `learn-dynamic-pro-ui/public/lms-copilot.bundle.js`.
- **Live Session Log (`session_20261119_155539_4j7m.jsonl`, `session_chat_76f1a06dc832.jsonl`):**
  - Verified live: `244` on first message (`screen-244` bypassed), `عايز افتح شاشة الفواتير` disambiguation (`33–41ms` tool latency) preserved with both tabs open, `سندات الصرف` -> `302`, `سندات القبض` -> `303`, and `افتح شاشة الاذون` -> `306`/`292` ask.

---

## 4. Remaining Cutover Tasks
- [ ] Complete Host ERP Phase 0 PR cleanup (`git rm --cached` on dev settings, rotate dev secrets) and switch `AllowLegacyErpLogin=false` after cutover.
- [ ] Connect live Dynamic Pro `.NET 9` MCP endpoint (`/c/<code>/mcp`, set `MCP_ENABLED=True`) and run 50-question evaluation (`tests/eval/mcp_eval_set.jsonl`).
