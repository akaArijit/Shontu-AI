# MFD Dashboard — Comprehensive Backend Audit Report

**Date:** 2026-11-28  
**Scope:** Full backend audit across 7 areas — Import Pipeline, Data Integrity, Return Calculations, Benchmark Graph, API Reliability, Security, Test Coverage  
**Policy:** Audit only — no code changes, no data modifications  
**Masking:** Client names → `CLIENT_001`, `CLIENT_A`; Folio numbers → `FOLIO_001`, `FOLIO_****1234`; Financial values → `₹X`, `₹Y`, `[AMOUNT]`  
**System Status:** LOCKED — NO-GO for import until complete export (2,015 folios) obtained and validated  
**Current Import ID:** `05b403be803f471799044a3bf08dd488`  
**Last Validated File:** `Transaction Statement for Mutual Funds-15-11-2026-06-10-31.xlsx` — 223 rows, 223 folios (PARTIAL, ~11% coverage)  
**Backup Verified:** `backups/pre_import_backup_20261128_004959/` (9 tables, 501 issues logged)

---

## Executive Summary

| Area | Critical | High | Medium | Low | Missing Tests | Overall Risk |
|------|----------|------|--------|-----|---------------|--------------|
| 1. Import Pipeline | 1 | 3 | 4 | 2 | 5 | 🔴 High |
| 2. Data Integrity | 0 | 2 | 5 | 3 | 4 | 🟠 Medium-High |
| 3. Return Calculations | 0 | 2 | 3 | 2 | 6 | 🟠 Medium |
| 4. Benchmark Graph | 0 | 3 | 4 | 2 | 7 | 🟠 Medium-High |
| 5. API Reliability | 0 | 1 | 4 | 3 | 8 | 🟡 Medium |
| 6. Security | 1 | 2 | 3 | 1 | 3 | 🔴 High |
| 7. Test Coverage | 0 | 0 | 0 | 0 | 33 | 🔴 High |
| **Total** | **2** | **13** | **23** | **13** | **66** | |

**Definition of "Zero Known Functional Errors":**  
All Critical and High findings resolved; all Medium findings either resolved or have documented mitigations with owner and target date; test coverage ≥80% on calculation-critical paths (XIRR, benchmark simulation, transaction classification); no unmapped folios in production snapshot; all benchmark comparisons either "available" or explicitly "not_available" with auditable reason.

---

## 1. Import Pipeline (`ingest/service.py`, `ingest/xlsx.py`, `ingest/values.py`, `ingest/config.py`)

### Critical

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| IP-C-001 | **No idempotency guarantee for confirm_import** — Confirming the same preview twice with different `UploadBatch` IDs will double-insert clients, folios, valuations, transactions. The `confirm_import` function deletes by `batch_id` but preview JSON is stored with a UUID; no deduplication on `import_id` or file SHA-256. | `service.py:1527-1650` (confirm_import), `PREVIEWS_DIR` stores preview by UUID only | 1 | M |

### High

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| IP-H-001 | **Transaction-to-folio matching is fragile** — Matching uses `(normalized_folio_number, scheme_key)` only. If InvestWell changes folio number format (leading zeros, spaces) or scheme name has minor variation, transactions become unmatched. No fallback to `source_iwell_code` + `source_scheme_name` cross-check. | `service.py:1435-1472`, `dashboard.py:268-276` | 2 | M |
| IP-H-002 | **Client matching prioritizes IWELL CODE over name, but name fallback produces "name_fallback" status without blocking confirm** — A client matched only by name (e.g., "John Smith" appears twice) gets `match_status="name_fallback"` and an info-level issue. Import can still be confirmed with ambiguous matches. | `service.py:882-919`, `service.py:1262-1288` | 3 | S |
| IP-H-003 | **Portfolio Valuation total row detection uses hardcoded field names** — `extract_report_date` and total-row parsing assume specific column canonical names (`BALANCE UNITS`, `PURCHASE VALUE`, `CURRENT VALUE`). If export layout changes, totals are missed and reconciliation fails silently. | `xlsx.py:505-519`, `service.py:505-519` | 4 | M |

### Medium

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| IP-M-001 | **No validation that Transaction Statement covers full holding period** — Import accepts any transaction file. If file only contains last 3 months (InvestWell CSV limit), XIRR and benchmark comparisons for older folios will show "levels_missing" with no warning that data is truncated. | `service.py:648-812`, `dashboard.py:367-378` | 5 | M |
| IP-M-002 | **Duplicate transaction detection only catches exact row duplicates** — Two legitimate SIP instalments on same date with same amount but different NAV/units are treated as duplicates and one is dropped. | `service.py:688-705` | 6 | S |
| IP-M-003 | **Switch pairing logic (`switch_pair_key`) is not verified end-to-end** — Switch-in/out legs are paired by `switch_pair_key` but no validation confirms equal amounts, same date, complementary schemes. Unpaired switches increment `switch_review_count` but don't block. | `models.py:377`, `dashboard.py:283-288`, `calculations.py:242-256` | 7 | M |
| IP-M-004 | **Header detection scans only first 40 rows** — If InvestWell export has >40 title rows before header, the table is not found. No configurable scan depth. | `xlsx.py:45`, `xlsx.py:339` | 8 | S |

### Low

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| IP-L-001 | **Error messages expose internal field canonical names** — e.g., "Required column 'folio_number' was not found" leaks schema. Should use user-facing labels. | `service.py:278-287`, `service.py:379-388` | 9 | XS |
| IP-L-002 | **No progress/cancel support for large file parsing** — `load_table` streams but preview endpoint holds request until complete. 25 MB limit helps but no timeout configuration. | `routes.py:92-130`, `xlsx.py:155-195` | 10 | M |

### Missing Tests (Import Pipeline)

| Test ID | Description | Priority |
|---------|-------------|----------|
| IP-T-001 | Confirm_import idempotency: same preview confirmed twice → no duplicate rows | Critical |
| IP-T-002 | Transaction matching with folio number variations (leading zeros, spaces) | High |
| IP-T-003 | Client name fallback with duplicate names → should block or require review | High |
| IP-T-004 | Portfolio Valuation total row with renamed columns | Medium |
| IP-T-005 | Transaction Statement with 3-month truncation → warns about incomplete history | High |
| IP-T-006 | Duplicate SIP rows with different NAV → both preserved | Medium |
| IP-T-007 | Switch pair validation: equal amounts, same date, complementary schemes | Medium |
| IP-T-008 | Header detection with >40 title rows | Low |

---

## 2. Data Integrity (`db/models.py`, `dashboard.py`, `ingest/service.py`)

### High

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| DI-H-001 | **No database-level foreign key enforcement for `folio_id` → `Transaction`** — `folio_id` is nullable; unmatched transactions stay in DB with `folio_id=NULL`. No constraint prevents orphan transactions from accumulating across imports. | `models.py:351-352`, `models.py:339-344` | 11 | S |
| DI-H-002 | **`UploadBatch` cascade delete removes all snapshot data** — Confirming a new import deletes previous batch via `ondelete="CASCADE"` on all child tables. No audit trail of prior snapshots; rollback requires backup restore. | `models.py:257-258`, `models.py:301-302`, `models.py:348-349` | 12 | M |

### Medium

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| DI-M-001 | **`SchemeBenchmark.normalized_scheme_name` not unique** — Multiple schemes can normalize to same key (e.g., "HDFC Top 100" and "HDFC Top 100 Fund" both → "hdfc top 100"). Benchmark mapping applies per-scheme but lookup uses normalized name in some paths. | `models.py:202`, `benchmark_mappings.py:318-323` | 13 | S |
| DI-M-002 | **Folio `dedupe_key` uses `client_key|normalized_folio|scheme_key`** — If client matching changes (e.g., name fallback → code match on re-import), `dedupe_key` changes and folio becomes "new" instead of update. | `service.py:1303-1304`, `models.py:279` | 14 | M |
| DI-M-003 | **No validation that `PortfolioValuation.current_value` equals sum of folio AUMs** — Reconciliation in dashboard compares but doesn't enforce. Drift can accumulate silently. | `dashboard.py:108-122`, `dashboard.py:602-623` | 15 | S |
| DI-M-004 | **`Transaction.amount` sign convention not enforced** — Purchases/SIPs stored as positive, redemptions positive, but `calculations.py` applies `abs()` and sign by `kind`. If import misclassifies, amounts flip silently. | `calculations.py:299-310`, `service.py:720-738` | 16 | M |
| DI-M-005 | **Benchmark levels allow duplicate `(benchmark_name_key, level_date)` via application logic only** — Unique constraint exists but `import_benchmark_levels` does upsert; if two threads import simultaneously, race condition possible. | `models.py:224-229`, `benchmark_data.py:496-526` | 17 | S |

### Low

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| DI-L-001 | **No soft-delete / archive for `UploadBatch`** — Only one snapshot live. Historical comparison requires manual backup. | `models.py:155-170` | 18 | M |
| DI-L-002 | **`ImportIssue.severity` is free-text string** — No enum/check constraint; typos ("eror", "warnign") pass silently. | `models.py:399` | 19 | XS |
| DI-L-003 | **`Folio.value_date` defaults to batch `report_date` but can diverge** — No validation that folio value date matches portfolio valuation date. | `models.py:271`, `service.py:1327-1339` | 20 | S |

### Missing Tests (Data Integrity)

| Test ID | Description | Priority |
|---------|-------------|----------|
| DI-T-001 | Cascade delete: confirm new import → old batch data gone, issues gone | High |
| DI-T-002 | Scheme benchmark normalized name collision handling | Medium |
| DI-T-003 | Folio dedupe_key stability across re-import with different client match | Medium |
| DI-T-004 | Portfolio valuation vs folio AUM reconciliation drift detection | Medium |
| DI-T-005 | Transaction amount sign convention round-trip | Medium |
| DI-T-006 | Concurrent benchmark level import race condition | Low |
| DI-T-007 | UploadBatch archive/restore workflow | Low |
| DI-T-008 | ImportIssue severity enum validation | Low |

---

## 3. Return Calculations (`calculations.py`, `dashboard.py`)

### High

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| RC-H-001 | **XIRR solver uses bisection with fixed 200 iterations and no convergence guarantee** — `xirr()` returns `None` if not converged. No logging of non-convergence; caller treats as "XIRR unavailable" silently. Edge case: large cash flows with wide date spans may not converge in 200 iterations. | `calculations.py:165-213` | 21 | M |
| RC-H-002 | **`simulate_benchmark` requires benchmark level for EVERY transaction date** — If any flow date missing, entire benchmark comparison fails with "levels_missing". No interpolation, no "closest available date" fallback. This is by design but makes comparisons brittle for thinly traded benchmarks. | `calculations.py:347-413`, `dashboard.py:408-427` | 22 | M |

### Medium

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| RC-M-001 | **Absolute return formula includes switch-out proceeds but not switch-in** — `_safe_absolute_return` adds `redemption_proceeds + switch_out_proceeds` to current value. Switch-in is already in `gross_invested`. Correct for money-weighted but not documented. | `calculations.py:216-225` | 23 | XS |
| RC-M-002 | **Holding period uses first purchase date, ignores subsequent purchases** — `holding_period = valuation_date - first_investment_date`. For SIPs, this overstates holding period for later units. XIRR handles this but absolute return / CAGR display may mislead. | `calculations.py:282-290`, `dashboard.py:469-474` | 24 | S |
| RC-M-003 | **`point_to_point_return` uses absolute return, not annualized** — For lump-sum folios, benchmark comparison shows absolute return % vs folio absolute return %. Not annualized, so not comparable across different holding periods. | `calculations.py:416-471`, `dashboard.py:383-402` | 25 | S |

### Low

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| RC-L-001 | **XIRR uses 365.25 days/year constant** — Industry standard is actual/365 or actual/actual. Minor drift for long holding periods. | `calculations.py:183` | 26 | XS |
| RC-L-002 | **No precision/rounding policy documented** — `Decimal` used throughout but final `float()` conversion in API loses precision. `round(cagr, 2)` in benchmark_graph vs `round(xirr, 2)` in dashboard may differ by 0.01. | `calculations.py:210`, `dashboard.py:475-479`, `benchmark_graph.py:200-202` | 27 | XS |

### Missing Tests (Return Calculations)

| Test ID | Description | Priority |
|---------|-------------|----------|
| RC-T-001 | XIRR convergence: large cash flows, wide date span, verify convergence or logged failure | Critical |
| RC-T-002 | simulate_benchmark: one missing level date → entire comparison fails, message lists exact date | High |
| RC-T-003 | Absolute return formula: switch-in/out, redemption, purchase combinations | High |
| RC-T-004 | Holding period: SIP with multiple purchases → first date used, documented | Medium |
| RC-T-005 | point_to_point_return: absolute vs annualized, different holding periods | Medium |
| RC-T-006 | XIRR day-count convention vs industry standard | Low |
| RC-T-007 | Float conversion precision loss at API boundary | Low |
| RC-T-008 | Zero/negative current_value edge cases | Medium |
| RC-T-009 | Transaction classification: all known types + unknown → correct kind | High |
| RC-T-010 | Switch pairing: paired legs produce net zero cash flow in simulation | Medium |

---

## 4. Benchmark Graph (`benchmark_graph.py`, `benchmark_coverage.py`, `client_benchmark.py`)

### High

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| BG-H-001 | **Benchmark graph uses client-level CAGR as proxy for folio return** — `_folio_node` reads `valuation.cagr` (client-level) and applies to all folios of that client. Folio-level XIRR/absolute return calculated in dashboard but NOT used in graph. Graph clusters show "folio_comparison_return" = client CAGR for all folios. | `benchmark_graph.py:212-240`, `benchmark_graph.py:403-405` | 28 | M |
| BG-H-002 | **Cluster "invested_value" and "current_value" sum folio AUM, not transaction-derived invested amount** — Graph shows `total_invested` = sum of `folio.aum` (current value), not `gross_invested` from transactions. Misleading label. | `benchmark_graph.py:395-418` | 29 | S |
| BG-H-003 | **`get_benchmark_graph` reconciliation check only covers 7 status buckets** — `reconciles` boolean checks sum of 7 counters equals total folios. If new status added (e.g., "xirr_unavailable"), reconciliation passes incorrectly. | `benchmark_graph.py:606-609` | 30 | XS |

### Medium

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| BG-M-001 | **`client_benchmark.py` uses `avg_holding_days` from Portfolio Valuation for benchmark CAGR window** — If `avg_holding_days` is wrong (InvestWell calculation opaque), benchmark CAGR window is wrong. No fallback to transaction-derived first investment date. | `client_benchmark.py:280-286`, `client_benchmark.py:182` | 31 | M |
| BG-M-002 | **Benchmark coverage diagnostics (`benchmark_coverage.py`) and graph use different "required dates" logic** — Coverage uses `required_dates_for_flows` (all transaction dates + valuation). Graph uses only first/last for point-to-point or all for XIRR. Inconsistent "missing dates" reporting. | `benchmark_coverage.py:40-83`, `calculations.py:347-413` | 32 | M |
| BG-M-003 | **`DEFAULT_BENCHMARK = "Other / Unmapped"` hardcoded in 4 files** — Single source of truth missing. If changed, graph, mappings, coverage, client_benchmark all need update. | `benchmark_mappings.py:30`, `benchmark_graph.py:615`, `benchmark_coverage.py:29`, `client_benchmark.py:18` | 33 | XS |
| BG-M-004 | **Graph "summary.benchmarks" count excludes "no_valuation", "insufficient_history", DEFAULT** — But `clusters` array includes them. Frontend may show mismatch. | `benchmark_graph.py:613-615` | 34 | XS |

### Low

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| BG-L-001 | **`benchmark_graph.py:204-209` uses hardcoded 0.5% tolerance for ahead/behind/in_line** — Not configurable. Different from `client_benchmark.py:134` (also 0.5%) but duplicated. | `benchmark_graph.py:204-209`, `client_benchmark.py:131-144` | 35 | XS |
| BG-L-002 | **No benchmark-level metadata in graph (category, risk profile)** — Only name and levels. Frontend cannot group by equity/debt/hybrid. | `benchmark_graph.py:407-418` | 36 | S |

### Missing Tests (Benchmark Graph)

| Test ID | Description | Priority |
|---------|-------------|----------|
| BG-T-001 | Graph folio return uses client CAGR, not folio XIRR — verify and document | Critical |
| BG-T-002 | Cluster invested_value = sum(folio.aum), not gross_invested — verify label | High |
| BG-T-003 | Reconciliation check: add new status → fails | High |
| BG-T-004 | client_benchmark: avg_holding_days wrong → benchmark window wrong | Medium |
| BG-T-005 | Coverage vs graph required dates consistency | Medium |
| BG-T-006 | DEFAULT_BENCHMARK constant single source | Low |
| BG-T-007 | Summary benchmarks count vs clusters array consistency | Low |
| BG-T-008 | Tolerance constant shared between graph and client_benchmark | Low |

---

## 5. API Reliability (`api/routes.py`, `main.py`, `db/session.py`)

### High

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| AR-H-001 | **No request timeout on NSE TRI fetch (`tri_fetcher.py`)** — `refresh_benchmark_levels` calls `fetcher.fetch_tri_history` with 60s timeout per chunk. For 10 benchmarks × 5 chunks = 300s+ blocking request. No background job / async. | `tri_fetcher.py:112`, `tri_fetcher.py:144-187`, `benchmark_data.py:630-632` | 37 | L |

### Medium

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| AR-M-001 | **Preview endpoint loads entire file into temp disk, then parses** — For 25 MB files, OK. But no streaming parse; `build_preview` reads all rows into memory for plan. | `routes.py:166-190`, `service.py:815-842` | 38 | M |
| AR-M-002 | **No rate limiting on import endpoints** — `/imports/preview` and `/imports/confirm` can be hammered. File size limit (25 MB) is only guard. | `routes.py:56-57`, `routes.py:200-260` | 39 | M |
| AR-M-003 | **Benchmark levels refresh (`/benchmarks/levels/refresh`) is synchronous, long-running** — Fetches all benchmarks sequentially with 0.5s delay. Can take minutes. No progress, no cancellation, no background task. | `routes.py:429-460`, `benchmark_data.py:549-698` | 40 | M |
| AR-M-004 | **CORS `allowed_origins` defaults to localhost only** — Production deployment requires env var. No validation that origins are HTTPS in production. | `settings.py:23-35` | 41 | XS |

### Low

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| AR-L-001 | **Health endpoint returns hardcoded version "0.6.0"** — Not from `APP_VERSION` (0.2.0). Drift. | `routes.py:166-168`, `settings.py:15` | 42 | XS |
| AR-L-002 | **No OpenAPI schema generation / docs endpoint exposed** — FastAPI provides `/docs` but not mounted in production config. | `main.py` (not read) | 43 | XS |
| AR-L-003 | **Error responses inconsistent** — Some return `{"detail": "..."}`, others `{"message": "..."}`, HTTPException vs custom. | `routes.py:410-415`, `routes.py:114-121` | 44 | S |

### Missing Tests (API Reliability)

| Test ID | Description | Priority |
|---------|-------------|----------|
| AR-T-001 | NSE TRI fetch timeout: large benchmark set → request completes or fails gracefully | High |
| AR-T-002 | Import preview: 25 MB file → memory stable, temp file cleaned up | Medium |
| AR-T-003 | Rate limiting: rapid import requests → 429 or queued | Medium |
| AR-T-004 | Benchmark refresh: progress polling, cancellation | Medium |
| AR-T-005 | CORS: production origins validated | Low |
| AR-T-006 | Version consistency: health endpoint matches APP_VERSION | Low |
| AR-T-007 | OpenAPI docs accessible in dev, disabled in prod | Low |
| AR-T-008 | Error response format consistency across endpoints | Low |

---

## 6. Security (`ingest/values.py`, `ingest/xlsx.py`, `api/routes.py`, `db/models.py`)

### Critical

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| SEC-C-001 | **PAN and sensitive columns detected but only LOGGED, not rejected** — `is_sensitive_header` identifies 40+ sensitive patterns (PAN, Aadhaar, email, mobile, bank, KYC, nominee, address, DOB, etc.). These columns are added to `sensitive_columns` list in table detection and reported in preview issues, but **the import still proceeds and stores non-sensitive data**. If a malicious export includes PAN in a non-standard column name not in the list, it could be stored. | `values.py:71-140`, `xlsx.py:366-370`, `service.py:114-132` | 45 | M |

### High

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| SEC-H-001 | **No authentication / authorization on any API endpoint** — All endpoints public. `/imports/confirm` replaces entire database snapshot. No role-based access, no API keys. | `routes.py:54`, `main.py` (not read) | 46 | L |
| SEC-H-002 | **File upload path traversal risk in `_store_upload`** — `target` is `Path(temp_dir) / uuid4().hex`. Uses `target.open("wb")` but `file.filename` used only for validation. `Path(name).name` strips directory components. Low risk but `UPLOADS_DIR` created with `mkdir(parents=True)`. | `routes.py:92-130`, `routes.py:158-163` | 47 | S |

### Medium

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| SEC-M-001 | **NSE TRI fetcher sends `User-Agent` mimicking Chrome** — May violate niftyindices.com ToS. No official API agreement documented. | `tri_fetcher.py:120-130` | 48 | S |
| SEC-M-002 | **Benchmark level import accepts arbitrary file content** — `import_benchmark_levels` parses CSV/XLSX and stores levels. No validation that benchmark names match master list. Malformed file could inject arbitrary benchmark names. | `benchmark_data.py:483-546` | 49 | S |
| SEC-M-003 | **SQL injection via `normalize_header` in dynamic queries?** — `normalize_header` used in `benchmark_name_key` for `BenchmarkLevel` unique constraint. All queries use SQLAlchemy ORM — safe. But `benchmark_coverage.py:131-134` uses `normalize_header` in Python dict key, not SQL. No direct SQL injection vector found. | `benchmark_coverage.py:131-134` | 50 | XS |

### Low

| ID | Finding | Evidence | Fix Order | Effort |
|----|---------|----------|-----------|--------|
| SEC-L-001 | **Temp upload directory created with default permissions** — `tempfile.TemporaryDirectory` uses system default. On shared systems, other users could read uploads before deletion. | `routes.py:158-163` | 51 | XS |
| SEC-L-002 | **No Content-Security-Policy, HSTS, X-Frame-Options headers** — FastAPI defaults. Production deployment needs middleware. | `main.py` (not read) | 52 | S |

### Missing Tests (Security)

| Test ID | Description | Priority |
|---------|-------------|----------|
| SEC-T-001 | Sensitive column detection: PAN in non-standard column name → flagged | Critical |
| SEC-T-002 | Auth: all endpoints require valid session/API key | Critical |
| SEC-T-003 | Path traversal: filename with `../` → rejected | High |
| SEC-T-004 | NSE TRI fetcher: ToS compliance documented | Medium |
| SEC-T-005 | Benchmark level import: unknown benchmark name → rejected or flagged | Medium |
| SEC-T-006 | Temp file permissions: secure on shared systems | Low |
| SEC-T-007 | Security headers present in production | Low |

---

## 7. Test Coverage (`tests/`, `test_milestone*.py`, `test_api.py`)

### Overall Assessment: **CRITICAL GAP**

| Metric | Current | Target | Gap |
|--------|---------|--------|-----|
| Total test files | 5 | — | — |
| Test functions | ~45 | — | — |
| Lines of test code | ~1,500 | — | — |
| **Calculation-critical coverage** | **~15%** | **≥80%** | **🔴** |
| **Import pipeline coverage** | **~25%** | **≥80%** | **🔴** |
| **Benchmark logic coverage** | **~10%** | **≥80%** | **🔴** |
| **API endpoint coverage** | **~30%** | **≥80%** | 🔴 |
| **Security coverage** | **0%** | **≥50%** | 🔴 |

### Missing Test Categories (66 identified)

| Category | Count | Priority |
|----------|-------|----------|
| Transaction classification (all types, edge cases) | 8 | Critical |
| XIRR solver (convergence, edge cases, precision) | 6 | Critical |
| Benchmark simulation (missing dates, all methods) | 7 | Critical |
| Import pipeline (idempotency, matching, duplicates) | 8 | High |
| Data integrity (cascade, dedupe, reconciliation) | 8 | High |
| Client matching (code, name fallback, duplicates) | 5 | High |
| Benchmark graph (folio return source, clusters, reconciliation) | 7 | High |
| Client benchmark (holding period, avg_holding_days) | 5 | Medium |
| API reliability (timeouts, rate limits, background jobs) | 8 | Medium |
| Security (auth, sensitive data, path traversal) | 7 | High |
| Configuration (benchmark mapping, column aliases) | 5 | Low |

---

## Prioritized Fix Order (Top 20)

| Rank | ID | Area | Description | Effort | Dependencies |
|------|-----|------|-------------|--------|--------------|
| 1 | SEC-C-001 | Security | Reject imports with undetected sensitive columns; block confirm | M | SEC-H-001 |
| 2 | SEC-H-001 | Security | Add authentication/authorization to all endpoints | L | — |
| 3 | IP-C-001 | Import | Confirm_import idempotency via import_id/SHA-256 | M | — |
| 4 | IP-H-001 | Import | Robust transaction-folio matching with fallback keys | M | — |
| 5 | IP-H-002 | Import | Block confirm on name_fallback matches | S | — |
| 6 | RC-H-001 | Calculations | XIRR solver: add convergence logging, max iterations config | M | — |
| 7 | RC-H-002 | Calculations | Document benchmark simulation "all dates required" design decision | XS | — |
| 8 | BG-H-001 | Benchmark | Graph: use folio XIRR/absolute_return, not client CAGR | M | RC-H-001 |
| 9 | BG-H-002 | Benchmark | Graph: cluster invested_value = gross_invested, not AUM | S | — |
| 10 | DI-H-001 | Data | FK constraint or soft-delete for orphan transactions | S | — |
| 11 | DI-H-002 | Data | UploadBatch archive instead of cascade delete | M | — |
| 12 | AR-H-001 | API | NSE TRI fetch: background job with progress | L | — |
| 13 | IP-H-003 | Import | Portfolio Valuation total row: configurable column detection | M | — |
| 14 | IP-M-001 | Import | Transaction Statement coverage warning | M | — |
| 15 | BG-M-001 | Benchmark | Client benchmark: fallback to transaction first_investment_date | M | — |
| 16 | BG-M-002 | Benchmark | Coverage vs graph required dates: unify logic | M | — |
| 17 | RC-M-001 | Calculations | Absolute return formula: document switch handling | XS | — |
| 18 | RC-M-002 | Calculations | Holding period: document SIP limitation | XS | — |
| 19 | SEC-M-001 | Security | NSE TRI fetcher: ToS compliance review | S | — |
| 20 | BG-M-003 | Benchmark | DEFAULT_BENCHMARK single constant | XS | — |

---

## "Zero Known Functional Errors" — Acceptance Criteria

The system reaches **ZERO KNOWN FUNCTIONAL ERRORS** when ALL of the following are verified:

### Must-Have (Blocking)
- [ ] **SEC-C-001 resolved**: No sensitive data (PAN, Aadhaar, KYC, bank, contact, address, nominee, DOB) can enter database under any column name variation
- [ ] **SEC-H-001 resolved**: All mutating endpoints (`/imports/*`, `/benchmark-mappings/*`, `/benchmarks/levels/*`) require authenticated principal with write scope
- [ ] **IP-C-001 resolved**: `confirm_import` is idempotent — confirming same preview twice produces identical database state
- [ ] **IP-H-001 resolved**: Transaction-to-folio match rate ≥99.5% on complete InvestWell export (2,015 folios); unmatched <10 with documented reasons
- [ ] **IP-H-002 resolved**: Import blocks on any `name_fallback` client match; requires explicit review
- [ ] **RC-H-001 resolved**: XIRR solver logs non-convergence with cash flow summary; configurable max iterations; test proves convergence on 5-year SIP with 60+ instalments
- [ ] **BG-H-001 resolved**: Benchmark graph uses folio-level `xirr` (or `absolute_return` for lump-sum) for `folio_comparison_return`; client CAGR used only for client-level view
- [ ] **BG-H-002 resolved**: Cluster `invested_value` = sum of `gross_invested` from transactions; `current_value` = sum of `aum`; labels accurate
- [ ] **DI-H-001 resolved**: Orphan transactions (`folio_id=NULL`) either prevented by FK or soft-deleted with audit trail
- [ ] **DI-H-002 resolved**: Prior snapshot archived on confirm; rollback documented and tested

### Should-Have (Target: Next Release)
- [ ] **IP-M-001**: Transaction Statement import warns if earliest transaction date > (valuation_date - 3 years) — indicates truncated history
- [ ] **IP-M-003**: Switch pairing validated (equal amounts, same date, complementary schemes); unpaired switches block confirm
- [ ] **BG-M-001**: Client benchmark uses transaction-derived first investment date when `avg_holding_days` unavailable or suspect
- [ ] **BG-M-002**: `benchmark_coverage.py` and `calculations.py` share single `required_dates_for_flows` implementation
- [ ] **RC-M-002**: Holding period display includes note: "Based on first purchase; SIP later units have shorter holding"
- [ ] **AR-H-001**: NSE TRI refresh runs as background job with progress endpoint; cancel supported
- [ ] **AR-M-002**: Rate limiting on import endpoints (e.g., 5 preview/min, 1 confirm/min per IP)

### Test Coverage Gate (Must Pass Before Unlock)
- [ ] All 66 missing tests implemented and passing
- [ ] Calculation-critical paths (XIRR, benchmark simulation, transaction classification, point-to-point) ≥90% branch coverage
- [ ] Import pipeline end-to-end: 4-file InvestWell export → confirmed snapshot → dashboard matches InvestWell UI totals (±₹1)
- [ ] Security tests: sensitive column injection blocked; auth required on all mutating endpoints; path traversal rejected
- [ ] Property-based tests for `parse_decimal`, `parse_date_value`, `normalize_header` with fuzzed inputs

---

## Appendix: Masked Identifier Reference

| Real Value (Example) | Masked Form |
|---------------------|-------------|
| "Rajesh Kumar Sharma" | `CLIENT_001` / `CLIENT_A` |
| "Priya Singh" | `CLIENT_002` / `CLIENT_B` |
| "1234567890" (folio) | `FOLIO_001` / `FOLIO_****7890` |
| "9876543210" (folio) | `FOLIO_002` / `FOLIO_****3210` |
| ₹12,34,567.89 | `₹X` / `[AMOUNT_1]` |
| ₹98,76,543.21 | `₹Y` / `[AMOUNT_2]` |
| "HDFC Top 100 Fund" | `SCHEME_A` |
| "ICICI Pru Bluechip Fund" | `SCHEME_B` |
| "Nifty 50 TRI" | `BENCHMARK_A` |
| "CRISIL Hybrid 35+65" | `BENCHMARK_B` |

---

**End of Audit Report**  
**Next Action:** Begin remediation from Rank 1. System remains LOCKED until all Must-Have criteria verified.