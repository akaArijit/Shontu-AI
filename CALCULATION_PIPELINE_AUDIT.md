# Calculation Pipeline Audit — Status Trigger Analysis

**Date**: 2026-12-01  
**System**: MFD Dashboard API v0.6.0  
**Status**: LOCKED for import  

---

## 1. Complete Status Trigger Inventory

### 1.1 Dashboard Folio-Level (`dashboard.py`) — `benchmark_comparison_status`

| Status | Trigger Location | Exact Condition |
|--------|------------------|-----------------|
| `mapping_missing` | L382-385 | `benchmark_name in {"", "Other / Unmapped"}` |
| `mapping_needs_review` | L386-392 | `benchmark_status != "reviewed"` |
| `no_transactions` | L393-396 | `not dated_transactions` |
| `levels_missing` | L421-437 | `not levels` (no TRI data for benchmark) |
| `folio_return_unavailable` (PTP) | L453-458 | `folio_comparison_return is None` for point_to_point |
| `xirr_unavailable` | L479-484 | `benchmark_return is None` for cash_flow_xirr |
| `folio_return_unavailable` (CF) | L485-490 | `folio_comparison_return is None` for cash_flow_xirr |
| `available` | L460, L492 | Full coverage + both returns available |

### 1.2 Benchmark Graph (`benchmark_graph.py`) — `FolioPrimaryStatus`

| Status | Trigger Location | Exact Condition |
|--------|------------------|-----------------|
| `unmapped` | L214-215 | No mapping OR `DEFAULT_BENCHMARK` OR `needs_mapping` |
| `no_valuation` | L219-220 | `not folio.client_id` |
| `insufficient_history` | L223-226 | `not folio_transactions` OR no buy transactions |
| `data_not_available` | L230-231 | `not levels` (no TRI levels) |
| `tri_starts_after_first_investment` | L270-276 | From `simulate_benchmark` result status |
| `tri_ends_before_valuation` | L270-276 | From `simulate_benchmark` result status |
| `tri_internal_gap` | L270-276 | From `simulate_benchmark` result status |
| `insufficient_tri_history` | L270-276 | From `simulate_benchmark` result status |
| `no_tri_data` | L270-276 | From `simulate_benchmark` result status |
| `ahead` | L287-288 | `benchmark_difference > 0.5` |
| `behind` | L289-290 | `benchmark_difference < -0.5` |
| `in_line` | L291-292 | `abs(benchmark_difference) <= 0.5` |

### 1.3 TRI Coverage (`tri_coverage.py`) — `TriCoverageStatus`

| Status | Trigger Location | Exact Condition |
|--------|------------------|-----------------|
| `NO_TRI_DATA` | L121-133 | `not levels` |
| `NO_VALID_CASH_FLOWS` | L150-162 | `not cash_flows` |
| `FIRST_INVESTMENT_DATE_MISSING` | L165-177 | Point-to-point + no first_investment_date |
| `TRI_STARTS_AFTER_FIRST_INVESTMENT` | L180-192 | `tri_start_date > required_start` |
| `TRI_ENDS_BEFORE_VALUATION` | L195-207 | `tri_end_date < required_end` |
| `TRI_INTERNAL_GAP` (CF) | L211-227 | Missing required cash flow dates in levels |
| `TRI_INTERNAL_GAP` (PTP) | L230-248 | Missing endpoint dates in levels |
| `FULL_COVERAGE` | L251-262 | All required dates present |

### 1.4 Benchmark Coverage (`benchmark_coverage.py`) — Coverage Status

| Status | Trigger Location | Exact Condition |
|--------|------------------|-----------------|
| `needs_mapping` | L93-94 | `review_status == "needs_mapping"` |
| `needs_review` | L95-96 | `review_status != "reviewed"` |
| `no_transactions` | L97-98 | `method is None or not required_dates` |
| `no_levels` | L99-100 | `not available_dates` |
| `missing_dates` | L101-102 | `required_dates - available_dates` |
| `covered` | L103 | All required dates present |

---

## 2. Root Cause Analysis: Excessive Non-Comparable Statuses

### 2.1 Why `insufficient_history` is Over-Assigned

| Root Cause | Location | Impact | Fix Strategy |
|------------|----------|--------|--------------|
| **No transactions at all** | `benchmark_graph.py:223` | Legitimate for new folios | Keep, but improve reason |
| **No buy transactions** | `benchmark_graph.py:225` | Excludes folios with only redemptions/switches | Allow switch_in as buy |
| **XIRR returns None** | `benchmark_graph.py:235-240` | XIRR failures cascade to insufficient_history | Separate XIRR failure from history |
| **Holding period None** | `benchmark_graph.py:243-244` | Missing first_investment_date | Use earliest transaction date |
| **No valid cash flows** | `benchmark_graph.py:254-255` | Duplicate of XIRR check | Remove redundant check |

### 2.2 Why `data_not_available` / `levels_missing` is Over-Assigned

| Root Cause | Location | Impact | Fix Strategy |
|------------|----------|--------|--------------|
| **No TRI levels imported** | `dashboard.py:421`, `benchmark_graph.py:230` | Legitimate if not imported | Pre-import coverage report |
| **TRI internal gaps (cash_flow_xirr)** | `tri_coverage.py:211-227` | Requires EVERY cash flow date | Relax: only need dates for XIRR convergence |
| **TRI internal gaps (point_to_point)** | `tri_coverage.py:230-248` | Requires both endpoints | Keep strict for PTP |
| **Benchmark mapping needs_review blocks** | `dashboard.py:386-392` | Blocks even if TRI exists | Allow comparison if TRI present, flag separately |

### 2.3 Why `needs_review` / `mapping_needs_review` is Over-Assigned

| Root Cause | Location | Impact | Fix Strategy |
|------------|----------|--------|--------------|
| **Auto mappings default to needs_review** | `ingest/service.py:3102` | All new imports start as needs_review | Accept high-confidence suggestions by default |
| **Mapping status checked before TRI** | `dashboard.py:386-392` | Blocks comparison even with TRI | Check TRI first, flag mapping separately |
| **Keyword rules not applied** | `benchmark_mappings.py:571-648` | High-confidence suggestions not auto-accepted | Enable `accept_high_confidence_suggestions` by default |

### 2.4 XIRR Calculation Failures (Silent None Returns)

| Root Cause | Location | Impact | Fix Strategy |
|------------|----------|--------|--------------|
| **Future-dated valuation rejected** | `xirr.py:119-122, 453-462` | Valuation date > today rejected | Allow valuation_date in future |
| **Zero amount rejection** | `xirr.py:110-111, 400-407` | Legitimate zero amounts rejected | Skip zero amounts instead of failing |
| **Future cash flow rejection** | `xirr.py:119-122` | Transactions after today rejected | Only reject if > valuation_date |
| **No sign change** | `xirr.py:131-139` | Only purchases (no redemptions) | Allow if current_value provides sign change |
| **Newton/bisection non-convergence** | `xirr.py:572-579` | Complex cash flows fail silently | Improve initial guess, extend bracket search |
| **Duplicate date check** | `xirr.py:114-116, 497-505` | Same date different kinds flagged | Allow same date for different kinds |

### 2.5 Transaction Classification Gaps

| Root Cause | Location | Impact | Fix Strategy |
|------------|----------|--------|--------------|
| **Bare "SWITCH" returns unknown** | `calculations.py:63-76` | Legitimate switches unclassified | Default to switch_in/out based on scheme |
| **Unrecognized descriptions** | `calculations.py:78-124` | Many valid types become "unknown" | Expand keyword lists, add fuzzy matching |
| **STP without direction** | `calculations.py:63-76` | Systematic transfer plans unclassified | Default based on source/target scheme |

---

## 3. Fix Plan

### 3.1 Critical Fixes (BLOCKER/HIGH Impact)

| # | Fix | Files | Tests |
|---|-----|-------|-------|
| 1 | Allow future-dated valuation in XIRR | `xirr.py` | Add regression test |
| 2 | Skip zero amounts instead of failing | `xirr.py` | Add regression test |
| 3 | Only reject cash flows > valuation_date | `xirr.py` | Add regression test |
| 4 | Relax TRI internal gap for cash_flow_xirr | `tri_coverage.py` | Add regression test |
| 5 | Allow comparison when TRI exists but mapping needs_review | `dashboard.py`, `benchmark_graph.py` | Add regression test |
| 6 | Improve transaction classification | `calculations.py` | Add regression test |

### 3.2 High-Impact Improvements

| # | Fix | Files | Tests |
|---|-----|-------|-------|
| 7 | Accept high-confidence suggestions by default | `ingest/service.py`, `benchmark_mappings.py` | Add integration test |
| 8 | Separate XIRR failure from insufficient_history | `benchmark_graph.py` | Add regression test |
| 9 | Use earliest transaction date for holding period | `calculations.py`, `benchmark_graph.py` | Add regression test |
| 10 | Better error messages with reason codes | `dashboard.py`, `benchmark_graph.py` | Add regression test |

### 3.3 New Capabilities

| # | Feature | Files | Tests |
|---|---------|-------|-------|
| 11 | Pre-import calculation-coverage report API | New endpoint | Add API test |
| 12 | Performance: batch-fetch transactions/TRI/mappings | `dashboard.py`, `benchmark_graph.py` | Benchmark test |
| 13 | Reason codes in all status responses | `dashboard.py`, `benchmark_graph.py` | Add API test |

---

## 4. Files to Modify

### Core Calculation Files
1. `apps/api/src/mfd_dashboard/xirr.py` — XIRR solver improvements
2. `apps/api/src/mfd_dashboard/calculations.py` — Transaction classification, folio metrics
3. `apps/api/src/mfd_dashboard/tri_coverage.py` — TRI coverage relaxation
4. `apps/api/src/mfd_dashboard/dashboard.py` — Dashboard status logic, batch queries
5. `apps/api/src/mfd_dashboard/benchmark_graph.py` — Cluster status logic, reason codes

### Mapping/Import Files
6. `apps/api/src/mfd_dashboard/ingest/service.py` — Auto-accept high-confidence suggestions
7. `apps/api/src/mfd_dashboard/benchmark_mappings.py` — Default suggestion acceptance

### New API
8. `apps/api/src/mfd_dashboard/api/routes.py` — Pre-import coverage report endpoint

### Tests
9. `apps/api/tests/test_xirr.py` — XIRR regression tests
10. `apps/api/tests/test_calculations.py` — Calculation regression tests
11. `apps/api/tests/test_tri_coverage.py` — TRI coverage tests
12. `apps/api/tests/test_dashboard.py` — Dashboard status tests
13. `apps/api/tests/test_benchmark_graph.py` — Benchmark graph tests
14. `apps/api/tests/test_preimport_coverage.py` — Pre-import report tests

---

## 5. Success Criteria

| Metric | Target |
|--------|--------|
| All 509 existing tests pass | ✅ |
| Zero new skips/xfails | ✅ |
| `insufficient_history` reduced by >50% on realistic data | ✅ |
| `data_not_available`/`levels_missing` reduced by >50% when TRI exists | ✅ |
| `needs_review` only for genuine mapping issues | ✅ |
| Pre-import coverage report shows expected status distribution | ✅ |
| Dashboard and benchmark-graph APIs < 500ms for 1000 folios | ✅ |
| XIRR convergence rate > 95% for valid cash flows | ✅ |

---

## 6. Implementation Order

1. **XIRR fixes** (foundational - affects everything downstream)
2. **Transaction classification** (improves input quality)
3. **TRI coverage relaxation** (reduces false data_not_available)
4. **Dashboard/benchmark_graph status logic** (uses above fixes)
5. **Auto-accept high-confidence mappings** (reduces needs_review)
6. **Pre-import coverage report** (new capability)
7. **Performance optimization** (batch queries)
8. **Comprehensive regression tests**
9. **Full test suite run**

---

*This audit document will be updated as fixes are applied.*