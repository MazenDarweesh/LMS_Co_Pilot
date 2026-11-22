# Milestone 12: ERP Purchases v2.5.0 Entity Resolution (Waves 1–3) & Unified Telemetry

**Date Range:** 2026-10-13 -> 2026-11-16  
**Status:** ✅ COMPLETED (Waves 1–3 Verified Live; Archived in `13c900f` upon M13 MCP Transition)  
**Repositories:** `DynamicProLearn` (Widget) + `LMS_CO_Pilot` (FastAPI) + `Dynamicpro/FrontEnd` (Host Bridge)

---

## 1. The Core Tension
1. **Unverified Guessing vs Strict Lookup Resolution:** Early form-filling relied on raw LLM extraction or DOM heuristics, risking wrong IDs on Arabic lookups (`SupplierID`, `StoreID`, `ProjectID`, `SafeAccounId`) or silent failures on host dropdowns.
2. **Double Form Opening & Host Bridge Drift:** Saving an invoice left `getActiveScreen()` returning empty `screenKey`, master-list filter dropdowns (`*_gd`) triggered false open-form detection, and `fallbackModels.SafeAccounId` in Host Bridge pointed to `SafeAccount`/`AccID` instead of `MonyAccount`/`AcID` (causing a ~6.1s timeout per invoice).
3. **Eager Bundle Load, Cash Settlement & Telemetry Fragmentation:** `lms-copilot.bundle.js` (`829.3 KB` with duplicate `zone.js` and `Router`) loaded on ERP startup, `POPaidCurrancy` was absent from DOM dropdown introspection, and browser/backend logs lived in separate formats.

---

## 2. Decisions & Architecture
1. **Strict v2.5.0 Registry & Resolver (`DynamicProLearn`):**
   - Arabic normalization + strict exact/synonym matching (`PurchasesEntityResolverService`) that halts on ambiguity (`ambiguous`) instead of guessing.
   - Confirmed safe header execution order (`PURCHASES_SAFE_HEADER_ORDER`):
     `POSetting -> CurrancyID -> SupplierID -> StoreID -> ProjectID -> SafeAccounId`
   - YAGNI cleanup: removed speculative `altValueKeys`/`altTextKeys` after live CDP verification locked `ProjectID -> ProductNonInventory (ProID/ProName)` and `SafeAccounId -> MonyAccount (AcID/AcName)`.
2. **Wave 3 Cash Settlement (`POPaidCurrancy`, Commits `d0d865b`, `078974f`, `0404aa7`):**
   - Added top-level `paid_amount` + `paid_cash` extraction in `erp_action_extractor.py`.
   - Enforced full-payment rule when "نقداً" has no explicit amount (`POPaidCurrancy = TotalOrder`), `paid > Total` partial failure guard, zero-paid warning when Safe is selected, and automatic `RemindCurrancy` recalculation after grid lines populate.
3. **Host Bridge & Performance (`Dynamicpro/FrontEnd` + `DynamicProLearn`):**
   - `b651c2bb` & `67ed4858` (Host ERP): unified `fallbackModels.SafeAccounId` to `MonyAccount`/`AcID`, added `item.AcID`, and switched `lms-copilot.bundle.js` to lazy load on first click (`0ms` ERP boot impact).
   - Commit `3db48ba`: removed duplicate `zone.js` polyfill and `Router` injection from `lms-copilot.bundle.js`, shrinking bundle from `829.3 KB` to `793.4 KB` (`798.1 KB` after Wave 3; later slimmed to `676.3 KB` in M13 `13c900f`).
4. **Unified JSONL Blackbox Telemetry (`LMS_CO_Pilot`, Commit `2e969bd`):**
   - `/erp/telemetry` delegates to `session_telemetry.append_session_event` with `BROWSER.*` stage prefixes and `trace_id` correlation.

---

## 3. Verification Proof
- **Live Invoice Save Wave 2 (`session_20261116_160534_ey2x.jsonl`, `trc_khmdm2`):**
  - `POID: 13777` (`#241`) saved with `ProjectID: 36965`, `SafeAccounId: 7619`, single `triggerAddNew()`.
  - `selectLookup('SafeAccounId', 7619)` latency dropped from `~6.1s` to **`69ms`**; full 6-header + row fill completed in **`565ms`**.
- **Live Cash Settlement Wave 3 (`session_20261116_165633_owy1.jsonl`):**
  - Partial (`POID 13779`: `200 - 50 = 150`), cash full (`POID 13778`: `200 - 200 = 0`), credit without safe (`trc_duv7ur`: `100`), safe without cash warning (`POID 13780`, `SafeAccounId` in `66ms`), and over-payment stop guard (`200 > 52`, unsaved).
- **Automated Checks at Wave 3 Close:**
  - `tsc -p tsconfig.element.json --noEmit` & `tsc -p tsconfig.spec.json --noEmit`: Exit `0`
  - Karma ERP Copilot suite: **`108 / 108 SUCCESS`**
  - Backend unit tests (`test_extraction_prompts.py`, etc.): **`22 passed`**

---

## 4. Next Milestone Transition
- Following Wave 3 closure, architecture shifted to **Dynamic Pro `.NET 9` Streamable HTTP MCP** (read-only/knowledge/reporting) paired with Unified General Chat & 821-Screen Bridge Navigation: see [M13 Dossier](M13_mcp_foundation_and_unified_chat.md) and [ERP_COPILOT_ROADMAP.md](file:///e:/Mazen/DynamicProLearn/docs/ERP_COPILOT_ROADMAP.md).
