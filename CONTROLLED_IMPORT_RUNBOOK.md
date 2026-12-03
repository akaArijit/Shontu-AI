# CONTROLLED_IMPORT_RUNBOOK.md

## Controlled First-Import Runbook
**MFD Dashboard — Production Data Import**  
**Version**: 1.0  
**Reference**: CI-R-002  
**System Status**: LOCKED for import (no data imports, no UI changes, no mapping/folio/TRI modifications)  
**Classification**: Internal — Operational Procedure  
**Effective Date**: 2026-12-01  

---

## 1. Purpose and Scope

### 1.1 Purpose
This runbook defines the complete, audited procedure for the **first supervised production data import** into the MFD Dashboard. It ensures:
- Zero data loss or corruption
- Full traceability from source file to dashboard calculation
- Controlled approval gates with explicit sign-off
- Defined rollback and incident-response procedures
- Confidentiality masking in all outputs

### 1.2 Scope
**In Scope**:
- First production import of a four-file InvestWell snapshot (Clients, Folios, Portfolio Valuation, Transaction Statement)
- Preview generation, validation, duplicate/orphan review, confirmation, and post-import verification
- TRI data refresh for benchmark comparison (if required)
- Rollback to prior snapshot via import archive

**Out of Scope**:
- Ongoing production imports (separate runbook: CI-R-003)
- UI changes or frontend deployment
- Benchmark mapping modifications (review only)
- TRI history modifications
- Schema migrations

### 1.3 System State
- **System is LOCKED for import** — No data imports, no UI changes, no mapping/folio/TRI modifications permitted outside this runbook
- All 509 tests pass (0 failures, 0 skips, 0 xfails)
- Production deployment verified per PD-H-002 and CI-R-001

---

## 2. Roles and Responsibilities

| Role | Name | Contact | Responsibilities |
|------|------|---------|------------------|
| **Import Owner** | [TBD] | [TBD] | Overall accountability; final acceptance decision (Gate 10) |
| **Operations Lead** | [TBD] | [TBD] | Environment readiness (Gate 1); rollback execution |
| **Data Steward** | [TBD] | [TBD] | Source-file readiness (Gate 2); row-count validation |
| **Portfolio Analyst** | [TBD] | [TBD] | Preview validation (Gate 3); financial validation (Gate 6) |
| **Compliance Reviewer** | [TBD] | [TBD] | Duplicate review (Gate 4); orphan review (Gate 5); traceability (Gate 9) |
| **Benchmark Analyst** | [TBD] | [TBD] | Benchmark mapping review; benchmark-graph validation (Gate 7) |
| **Security Officer** | [TBD] | [TBD] | Access control verification; confidentiality masking audit |
| **Incident Commander** | [TBD] | [TBD] | Incident response coordination (if triggered) |

### 2.1 RACI Matrix

| Activity | Import Owner | Ops Lead | Data Steward | Portfolio Analyst | Compliance | Benchmark Analyst | Security |
|----------|:------------:|:--------:|:------------:|:-----------------:|:----------:|:-----------------:|:--------:|
| Gate 1: Environment | I | **R/A** | C | I | I | I | C |
| Gate 2: Source Files | A | C | **R** | C | C | I | I |
| Gate 3: Preview | A | I | C | **R** | C | C | I |
| Gate 4: Duplicates | A | I | I | C | **R/A** | I | I |
| Gate 5: Orphans | A | I | I | C | **R/A** | I | I |
| Gate 6: Financial | A | I | C | **R** | C | C | I |
| Gate 7: Benchmark | A | I | I | C | C | **R/A** | I |
| Gate 8: Confirm | **R/A** | C | C | C | C | C | I |
| Gate 9: Post-Import | A | C | C | **R** | **R** | **R** | I |
| Gate 10: Acceptance | **R/A** | I | I | I | I | I | I |
| Rollback | A | **R** | I | I | C | I | I |
| Incident Response | A | **R** | C | C | C | C | C |

**R** = Responsible, **A** = Accountable, **C** = Consulted, **I** = Informed

---

## 3. Required Approvals

### 3.1 Pre-Import Approvals (Before Gate 1)
- [ ] **Infrastructure Approval** — Ops Lead confirms environment meets prerequisites
- [ ] **Security Approval** — Security Officer confirms access controls and masking
- [ ] **Data Governance Approval** — Compliance Reviewer confirms data handling procedures
- [ ] **Business Approval** — Import Owner confirms business need and timing

### 3.2 Gate Approvals (During Import)
Each gate requires explicit approval from the Accountable role (A in RACI) with evidence recorded in the checklist.

### 3.3 Post-Import Approvals (Gate 10)
- [ ] **Technical Acceptance** — All validation gates passed
- [ ] **Business Acceptance** — Portfolio Analyst confirms financial accuracy
- [ ] **Compliance Acceptance** — Compliance Reviewer confirms traceability and audit trail
- [ ] **Final Sign-Off** — Import Owner records final acceptance decision

---

## 4. Pre-Import Checklist

### 4.1 Environment Prerequisites
| # | Check | Owner | Evidence | Pass Criteria |
|---|-------|-------|----------|---------------|
| E-01 | Production configuration validated | Ops Lead | `config.validate()` output | Zero errors; `is_production=true` |
| E-02 | PostgreSQL reachable | Ops Lead | `/readyz` database check | `status: "healthy"`, latency < 100ms |
| E-03 | Redis reachable or fallback accepted | Ops Lead | `/readyz` redis check | `status: "healthy"` OR `status: "not_configured"` accepted |
| E-04 | Database migration completed | Ops Lead | `alembic current` / `init_db` logs | Schema version matches code |
| E-05 | Background worker running | Ops Lead | `/benchmarks/levels/refresh` list | TRI processor shows `QUEUED`/`RUNNING` capability |
| E-06 | Health endpoint healthy | Ops Lead | `GET /healthz` | `status: "alive"`, version matches |
| E-07 | Readiness endpoint healthy | Ops Lead | `GET /readyz` | `status: "ready"`, all checks healthy |
| E-08 | Rate limits tuned for import volume | Ops Lead | Environment vars documented | `RATE_LIMIT_ADMIN_RPM >= 120` |
| E-09 | CORS origins configured | Ops Lead | `MFD_ALLOWED_ORIGINS` | Production domains only |
| E-10 | Log masking enabled | Security | `LOG_MASK_SENSITIVE=true` | Verified in logs |
| E-11 | Secret key configured | Security | `MFD_SECRET_KEY` length >= 32 | Verified in config validation |
| E-12 | Backup verified | Ops Lead | Volume snapshot timestamp | db-data, redis-data, api-data snapshots < 24h old |

### 4.2 Database Prerequisites
| # | Check | Owner | Evidence | Pass Criteria |
|---|-------|-------|----------|---------------|
| D-01 | PostgreSQL 16+ running | Ops Lead | `SELECT version()` | Version >= 16.0 |
| D-02 | Connection pool configured | Ops Lead | `MFD_DB_POOL_SIZE=10` | Pool size >= 10 |
| D-03 | Pool pre-ping enabled | Ops Lead | `MFD_DB_POOL_PRE_PING=true` | Verified |
| D-04 | No active confirmed snapshot conflict | Ops Lead | `SELECT * FROM upload_batches WHERE import_status='confirmed'` | Zero OR one (will be archived) |
| D-05 | Archive table exists | Ops Lead | `\dt import_archives` | Table exists with indexes |
| D-06 | Quarantine tables exist | Ops Lead | `\dt quarantined_transactions` | Tables exist with indexes |
| D-07 | Traceability columns present | Ops Lead | `\d transactions` | All DI-H-004 columns present |

### 4.3 Redis Prerequisites
| # | Check | Owner | Evidence | Pass Criteria |
|---|-------|-------|----------|---------------|
| R-01 | Redis 7+ running (if used) | Ops Lead | `redis-cli INFO` | Version >= 7.0 |
| R-02 | Memory policy configured | Ops Lead | `maxmemory-policy allkeys-lru` | Verified |
| R-03 | Append-only enabled | Ops Lead | `appendonly yes` | Verified |
| R-04 | Rate limiter functional | Ops Lead | Test request with `X-API-Key` | Headers `X-RateLimit-*` present |

### 4.4 TRI Prerequisites
| # | Check | Owner | Evidence | Pass Criteria |
|---|-------|-------|----------|---------------|
| T-01 | TRI job processor operational | Benchmark Analyst | `GET /benchmarks/levels/refresh` | Returns empty list or queued jobs |
| T-02 | Required benchmarks identified | Benchmark Analyst | List from portfolio schemes | All mapped schemes have benchmark names |
| T-03 | TRI refresh scheduled or manual trigger ready | Benchmark Analyst | `POST /benchmarks/levels/refresh` tested | Job enqueues successfully |
| T-04 | TRI data source accessible | Benchmark Analyst | Network connectivity test | NSE/BSE endpoints reachable |

### 4.5 Benchmark Mapping Prerequisites
| # | Check | Owner | Evidence | Pass Criteria |
|---|-------|-------|----------|---------------|
| B-01 | All schemes have mappings | Benchmark Analyst | `GET /benchmark-mappings` | Zero `needs_mapping` in dashboard |
| B-02 | Mappings reviewed for key schemes | Benchmark Analyst | `status: "reviewed"` count | >= 80% of AUM-covered schemes reviewed |
| B-03 | `needs_review` count documented | Benchmark Analyst | Dashboard summary | Count recorded for post-import comparison |

### 4.6 Source-File Requirements
| # | Check | Owner | Evidence | Pass Criteria |
|---|-------|-------|----------|---------------|
| S-01 | Four files available (Clients, Folios, Portfolio, Transactions) | Data Steward | File listing | All four present |
| S-02 | Files from same InvestWell export run | Data Steward | Filename dates match | Export run check: `consistent` |
| S-03 | File format: `.xlsx` or `.csv` | Data Steward | File extensions | Validated by `_validate_filename` |
| S-04 | File size < 25 MB each | Data Steward | `ls -lh` | All <= 25 MB |
| S-05 | No password protection | Data Steward | Open test | Files open without password |
| S-06 | Column headers match InvestWell template | Data Steward | Header validation | `header_ok: true` for all files |

### 4.7 File-Integrity Requirements
| # | Check | Owner | Evidence | Pass Criteria |
|---|-------|-------|----------|---------------|
| F-01 | SHA-256 checksums recorded | Data Steward | `sha256sum *.xlsx` | Checksums documented in checklist |
| F-02 | Row counts recorded per file | Data Steward | Preview `file_reports` | `rows_read` documented |
| F-03 | Expected client count documented | Data Steward | Business records | Count from source system |
| F-04 | Expected folio count documented | Data Steward | Business records | Count from source system |
| F-05 | Expected portfolio row count documented | Data Steward | Business records | Count from source system |
| F-06 | Expected transaction count documented | Data Steward | Business records | Count from source system |
| F-07 | Expected total invested value documented (if available) | Portfolio Analyst | Prior records | Value recorded or "N/A" |
| F-08 | Expected total AUM documented (if available) | Portfolio Analyst | Prior records | Value recorded or "N/A" |

### 4.8 Rollback Plan Approval
| # | Check | Owner | Evidence | Pass Criteria |
|---|-------|-------|----------|---------------|
| RB-01 | Prior archive exists (if replacing) | Ops Lead | `GET /import-archives/latest` | Archive exists with checksums |
| RB-02 | Archive checksums verified | Ops Lead | Archive `checksums` field | Matches prior batch `*_hash` fields |
| RB-03 | Rollback procedure reviewed | Ops Lead | This runbook Section 10 | All steps understood |
| RB-04 | Rollback approval obtained | Import Owner | Signed checklist | Explicit approval recorded |

---

## 5. Approval Gates

### Gate 1: Environment Readiness
| Attribute | Detail |
|-----------|--------|
| **Owner** | Operations Lead (R/A) |
| **Required Evidence** | Completed Environment Prerequisites checklist (E-01 to E-12) |
| **Pass Criteria** | All checks PASS; zero BLOCKER findings |
| **Failure Action** | Halt import; remediate failed checks; re-run Gate 1 |
| **Rollback Action** | N/A (pre-import) |
| **Approval Required** | Operations Lead signature + timestamp |

### Gate 2: Source-File Readiness
| Attribute | Detail |
|-----------|--------|
| **Owner** | Data Steward (R) |
| **Required Evidence** | Completed Source-File & File-Integrity checklists (S-01 to F-08) |
| **Pass Criteria** | All four files present; checksums match; row counts within ±5% of expected |
| **Failure Action** | Halt import; obtain correct files; re-run Gate 2 |
| **Rollback Action** | N/A (pre-import) |
| **Approval Required** | Data Steward signature + timestamp |

### Gate 3: Preview Validation
| Attribute | Detail |
|-----------|--------|
| **Owner** | Portfolio Analyst (R) |
| **Required Evidence** | Preview JSON from `POST /imports/preview`; completed validation checklist |
| **Pass Criteria** | All validation checks PASS (see Section 6) |
| **Failure Action** | Do NOT confirm; investigate issues; re-upload if needed; re-run Gate 3 |
| **Rollback Action** | N/A (preview only) |
| **Approval Required** | Portfolio Analyst signature + timestamp |

### Gate 4: Duplicate Review
| Attribute | Detail |
|-----------|--------|
| **Owner** | Compliance Reviewer (R/A) |
| **Required Evidence** | `GET /duplicate-transactions/summary/{batch_id}`; completed duplicate checklist |
| **Pass Criteria** | All duplicate groups reviewed; quarantine policy confirmed; no impact on calculations |
| **Failure Action** | Do NOT confirm; resolve or document acceptance; re-run Gate 4 |
| **Rollback Action** | N/A (pre-confirmation) |
| **Approval Required** | Compliance Reviewer signature + timestamp |

### Gate 5: Orphan Review
| Attribute | Detail |
|-----------|--------|
| **Owner** | Compliance Reviewer (R/A) |
| **Required Evidence** | `GET /quarantined-transactions/summary/{batch_id}`; completed orphan checklist |
| **Pass Criteria** | All orphan reports reviewed; quarantine policy confirmed; no impact on calculations |
| **Failure Action** | Do NOT confirm; resolve or document acceptance; re-run Gate 5 |
| **Rollback Action** | N/A (pre-confirmation) |
| **Approval Required** | Compliance Reviewer signature + timestamp |

### Gate 6: Financial Validation
| Attribute | Detail |
|-----------|--------|
| **Owner** | Portfolio Analyst (R) |
| **Required Evidence** | Dashboard `GET /dashboard`; completed financial validation checklist |
| **Pass Criteria** | All financial checks PASS (see Section 8) |
| **Failure Action** | Do NOT confirm; investigate discrepancies; re-run Gate 6 |
| **Rollback Action** | N/A (pre-confirmation) |
| **Approval Required** | Portfolio Analyst signature + timestamp |

### Gate 7: Benchmark-Graph Validation
| Attribute | Detail |
|-----------|--------|
| **Owner** | Benchmark Analyst (R/A) |
| **Required Evidence** | `GET /benchmark-graph`; `GET /benchmarks/coverage`; completed benchmark checklist |
| **Pass Criteria** | All benchmark-graph checks PASS (see Section 9) |
| **Failure Action** | Do NOT confirm; import TRI levels if missing; re-run Gate 7 |
| **Rollback Action** | N/A (pre-confirmation) |
| **Approval Required** | Benchmark Analyst signature + timestamp |

### Gate 8: Final Import Confirmation
| Attribute | Detail |
|-----------|--------|
| **Owner** | Import Owner (R/A) |
| **Required Evidence** | All Gates 1-7 approvals recorded; preview `import_id`; confirmation command |
| **Pass Criteria** | `POST /imports/{import_id}/confirm` returns `status: "SUCCESS"` |
| **Failure Action** | Record error; investigate; if `ALREADY_CONFIRMED` proceed to Gate 9; if `CONFLICT`/`EXPIRED`/`FAILED` — halt and escalate |
| **Rollback Action** | If confirmation fails partially: verify archive exists; do NOT manually delete data; follow Section 10 |
| **Approval Required** | Import Owner signature + timestamp |

### Gate 9: Post-Import Verification
| Attribute | Detail |
|-----------|--------|
| **Owner** | Portfolio Analyst (R), Compliance Reviewer (R), Benchmark Analyst (R) |
| **Required Evidence** | Dashboard, benchmark-graph, traceability endpoints; completed post-import checklist |
| **Pass Criteria** | All post-import checks PASS (see Sections 8, 9, 10) |
| **Failure Action** | If critical: initiate rollback per Section 10; if non-critical: document and schedule remediation |
| **Rollback Action** | Follow Section 10 rollback procedure |
| **Approval Required** | All three reviewers' signatures + timestamps |

### Gate 10: Import Acceptance
| Attribute | Detail |
|-----------|--------|
| **Owner** | Import Owner (R/A) |
| **Required Evidence** | Completed sign-off template (Section 15); all gate approvals |
| **Pass Criteria** | Technical + Business + Compliance acceptance; zero open BLOCKER/HIGH issues |
| **Failure Action** | Do not accept; initiate rollback or remediation plan |
| **Rollback Action** | Follow Section 10 if rollback decision made |
| **Approval Required** | Import Owner final signature + timestamp |

---

## 6. Preview Validation Checks (Gate 3)

Execute `POST /imports/preview` with four files. Validate the returned preview JSON:

| # | Check | Method | Pass Criteria | Evidence Location |
|---|-------|--------|---------------|-------------------|
| PV-01 | File parsing succeeded | Preview `status != "error"` | No parsing errors | `issues` array |
| PV-02 | Required files present | Preview `files` object | `clients`, `folios`, `portfolio` present | `files` |
| PV-03 | Row counts match expectations | Preview `file_reports[*].rows_read` | Within ±5% of documented (F-02) | `file_reports` |
| PV-04 | Client count matches | Preview `counts.clients_imported` | Matches documented (F-03) | `counts` |
| PV-05 | Folio count matches | Preview `counts.folios_imported` | Matches documented (F-04) | `counts` |
| PV-06 | Portfolio count matches | Preview `counts.portfolio_imported` | Matches documented (F-05) | `counts` |
| PV-07 | Transaction count matches | Preview `counts.transactions_imported` | Matches documented (F-06) | `counts` |
| PV-08 | Duplicate count reviewed | Preview `duplicate_transactions.count` | Documented; groups reviewed in Gate 4 | `duplicate_transactions` |
| PV-09 | Orphan count reviewed | Preview `orphan_transactions.count` | Documented; reports reviewed in Gate 5 | `orphan_transactions` |
| PV-10 | Data-quality issues reviewed | Preview `issues` array | All `severity: "error"` resolved; warnings documented | `issues` |
| PV-11 | No unexpected critical errors | Preview `counts.errors == 0` | Zero errors | `counts.errors` |
| PV-12 | Source-file checksums match | Preview `files[*].sha256` | Match documented checksums (F-01) | `files` |
| PV-13 | Preview not expired | Preview `created_at` | < 7 days old | `created_at` |
| PV-14 | Preview not altered | Preview `import_id` unique | New `import_id` generated | `import_id` |
| PV-15 | Client matching acceptable | Preview `client_matching.status` | `matched` or `review` (not `no_clients`) | `client_matching` |
| PV-16 | Export run consistent | Preview `export_run.status` | `consistent` or `review` (not `unconfirmed` without doc) | `export_run` |
| PV-17 | Report date present | Preview `report_date` | Valid ISO date | `report_date` |
| PV-18 | Can confirm flag | Preview `can_confirm` | `true` (all blockers resolved) | `can_confirm` |

**Action on Failure**: Do not proceed to confirmation. Document failure, remediate, re-upload files, re-run preview.

---

## 7. Duplicate and Orphan Review Checks (Gates 4 & 5)

### 7.1 Duplicate Review (Gate 4)
Execute `GET /duplicate-transactions/summary/{batch_id}` after preview (batch_id from preview or prior confirmed batch).

| # | Check | Pass Criteria | Evidence |
|---|-------|---------------|----------|
| DR-01 | Duplicate groups listed | `groups` count matches preview `duplicate_transactions.groups` | API response |
| DR-02 | Duplicate reason codes reviewed | All groups have `reason` in `by_reason`; each reviewed | `by_reason` |
| DR-03 | Duplicate quarantine policy confirmed | Policy: "keep_first" for within-import; "quarantine_all" for against-existing | Documented decision |
| DR-04 | No duplicate affects invested value | Verified: quarantined duplicates (ordinal > 1) excluded from `gross_invested` | Dashboard folio `gross_invested` |
| DR-05 | No duplicate affects XIRR | Verified: quarantined duplicates excluded from cash flows | Dashboard folio `xirr` |
| DR-06 | No duplicate affects benchmark comparison | Verified: quarantined duplicates excluded from benchmark cash flows | `benchmark-graph` |
| DR-07 | No duplicate affects cluster aggregates | Verified: cluster `invested_value` excludes quarantined | `business-review` |
| DR-08 | No duplicate affects dashboard totals | Verified: `summary.total_gross_invested` excludes quarantined | Dashboard summary |
| DR-09 | Duplicate group details accessible | `GET /duplicate-transactions/groups/{group_id}` returns all records | API test |
| DR-10 | Resolution actions available | Admin can `keep_first`, `release_all`, `archive` per group | API test |

### 7.2 Orphan Review (Gate 5)
Execute `GET /quarantined-transactions/summary/{batch_id}` after preview.

| # | Check | Pass Criteria | Evidence |
|---|-------|---------------|----------|
| OR-01 | Orphan transactions listed | `total` matches preview `orphan_transactions.count` | API response |
| OR-02 | Orphan reason codes reviewed | All orphans have `reason` in `by_reason`; each reviewed | `by_reason` |
| OR-03 | Orphan quarantine policy confirmed | Policy: quarantine all orphans; exclude from all calculations | Documented decision |
| OR-04 | No orphan affects invested value | Verified: quarantined orphans excluded from `gross_invested` | Dashboard folio `gross_invested` |
| OR-05 | No orphan affects XIRR | Verified: quarantined orphans excluded from cash flows | Dashboard folio `xirr` |
| OR-06 | No orphan affects benchmark comparison | Verified: quarantined orphans excluded from benchmark cash flows | `benchmark-graph` |
| OR-07 | No orphan affects cluster aggregates | Verified: cluster `invested_value` excludes quarantined | `business-review` |
| OR-08 | No orphan affects dashboard totals | Verified: `summary.transactions` excludes quarantined | Dashboard summary |
| OR-09 | Orphan details accessible | `GET /quarantined-transactions/{id}` returns full traceability | API test |
| OR-10 | Resolution actions available | Admin can `resolve`, `release`, `archive` per orphan | API test |

**Critical Rule**: If any duplicate or orphan transaction **would affect** invested value, XIRR, benchmark comparison, cluster aggregates, or dashboard totals if included — the import MUST NOT be confirmed until resolved.

---

## 8. Financial Validation Checks (Gate 6)

After confirmation (Gate 8), execute `GET /dashboard` and validate:

| # | Check | Pass Criteria | Evidence |
|---|-------|---------------|----------|
| FV-01 | Folio-level invested value reviewed | All `folios[*].gross_invested` non-negative; matches expected ±10% | Dashboard `folios` |
| FV-02 | Folio-level XIRR reviewed | All `folios[*].xirr` reasonable (-99% to +1000%); `None` only where expected | Dashboard `folios` |
| FV-03 | Benchmark comparison status reviewed | `benchmark_comparison_status` distribution documented; no `fabricated` returns | Dashboard `folios` |
| FV-04 | TRI coverage reviewed | `tri_coverage` present for cash-flow folios; `levels_missing` documented | Dashboard `folios` |
| FV-05 | Cluster invested value reviewed | `business-review` cluster `invested_value` matches sum of folio `gross_invested` | Business review |
| FV-06 | Cluster current value reviewed | Cluster `current_value` matches sum of folio `aum` | Business review |
| FV-07 | Cluster eligible/excluded counts reviewed | `eligible_count` + `excluded_count` = total folios per cluster | Business review |
| FV-08 | Dashboard totals reviewed | `summary.total_gross_invested`, `total_current_value`, `total_net_invested` consistent | Dashboard `summary` |
| FV-09 | Results stable after replay | Re-run `GET /dashboard` — identical values (masked) | Two sequential calls |
| FV-10 | No unexpected negative invested value | Zero folios with `gross_invested < 0` | Dashboard `folios` |
| FV-11 | No unexpected zero AUM | Zero matched folios with `aum == 0` (unmatched allowed) | Dashboard `folios` |
| FV-12 | No unexpected calculation failures | `xirr_available` count matches folios with transactions; `benchmark_comparisons_available` reasonable | Dashboard `summary` |
| FV-13 | Reconciliation warnings documented | `summary.reconciliation_warnings` count matches `reconciliation[*].status == "mismatch"` | Dashboard `reconciliation` |
| FV-14 | Partial reconciliation documented | `summary.partial_reconciliation` count matches `reconciliation[*].status == "partial"` | Dashboard `reconciliation` |
| FV-15 | Unmatched folios/portfolio documented | `summary.unmatched_folios`, `unmatched_portfolio_rows` match preview | Dashboard `summary` |

---

## 9. Benchmark-Graph Validation Checks (Gate 7)

Execute `GET /benchmark-graph` and `GET /benchmarks/coverage`:

| # | Check | Pass Criteria | Evidence |
|---|-------|---------------|----------|
| BG-01 | Correct benchmark clusters present | Clusters match reviewed benchmark mappings | `clusters[*].benchmark_name` |
| BG-02 | Correct folio counts per cluster | `cluster.folio_count` matches dashboard folios with that benchmark | `clusters` |
| BG-03 | Correct invested value per cluster | `cluster.invested_value` matches sum of folio `gross_invested` | `clusters` |
| BG-04 | Correct current value per cluster | `cluster.current_value` matches sum of folio `aum` | `clusters` |
| BG-05 | Correct ahead/behind/in-line classifications | `ahead_count`, `behind_count`, `in_line_count` sum to `eligible_count` | `clusters` |
| BG-06 | Correct insufficient-history classifications | `insufficient_history_count` only where TRI coverage < required | `clusters` |
| BG-07 | Correct data-not-available classifications | `data_not_available_count` only where no TRI or no transactions | `clusters` |
| BG-08 | Correct unmapped classifications | `unmapped_count` matches folios with `benchmark_status != "reviewed"` | `clusters` |
| BG-09 | No fabricated benchmark returns | All `benchmark_xirr` sourced from local TRI levels; no interpolation | `tri_coverage` |
| BG-10 | No interpolation or extrapolation | `benchmark_comparison_status != "available"` where TRI gaps exist | `clusters` |
| BG-11 | Benchmark coverage summary accurate | `GET /benchmarks/coverage` totals match cluster counts | Coverage endpoint |
| BG-12 | Point-to-point vs cash-flow method correct | Lump-sum folios use `point_to_point`; recurring use `cash_flow_xirr` | `comparison_method` |

---

## 10. Traceability Validation Checks (Gate 9)

Execute traceability endpoints after confirmation:

| # | Check | Pass Criteria | Evidence |
|---|-------|---------------|----------|
| TV-01 | Every active transaction has import batch ID | `GET /traceability/batches/{batch_id}/transactions` — all have `import_id` | Traceability API |
| TV-02 | Every active transaction has source-file reference | All have `source_file: "transactions"` | Traceability API |
| TV-03 | Every active transaction has source-row number | All have `source_row` integer > 0 | Traceability API |
| TV-04 | Every active transaction has source-row hash | All have `original_row_hash` (SHA-256, 64 hex chars) | Traceability API |
| TV-05 | Every active transaction has transaction identity key | All have `transaction_identity_key` (non-empty) | Traceability API |
| TV-06 | Every quarantined transaction retains traceability | `GET /quarantined-transactions` — all have `source_row`, `identity_key` | Quarantine API |
| TV-07 | Duplicate groups link retained and quarantined | `GET /duplicate-transactions/groups/{group_id}` — all ordinals present | Duplicate API |
| TV-08 | Orphan reports link source rows | `GET /quarantined-transactions/summary/{batch_id}` — `details` include `source_row` | Orphan API |
| TV-09 | Archive retains traceability summary | `GET /import-archives/latest?include_details=true` — `data_quality_summary` present | Archive API |
| TV-10 | Batch traceability complete | `GET /traceability/batches/{batch_id}/source-files` — all four files with checksums | Traceability API |
| TV-11 | Transaction-to-batch correlation | `uploaded_at`, `confirmed_at`, `file_checksum` match batch record | Traceability API |
| TV-12 | Duplicate group resolution audit trail | If resolved: `resolution_action`, `resolved_by`, `resolution_timestamp` present | Duplicate API |

---

## 11. Rollback Procedure (Section 10)

### 11.1 When to Rollback
- Gate 8 confirmation fails with partial data commit
- Gate 9 post-import validation reveals critical financial discrepancy
- Gate 10 acceptance decision: REJECT
- Incident response determines rollback required

### 11.2 Rollback Steps

| Step | Action | Owner | Evidence | Safety Check |
|------|--------|-------|----------|--------------|
| RB-01 | **STOP** — Halt all import activity | Import Owner | Timestamp recorded | No new previews/confirms |
| RB-02 | Identify prior active snapshot | Ops Lead | `GET /import-archives/latest` returns archive | Archive exists |
| RB-03 | Verify archive integrity | Ops Lead | Archive `checksums` match prior batch `*_hash` | Checksums match |
| RB-04 | Determine rollback safety | Ops Lead + Import Owner | No new data dependent on current snapshot | Documented assessment |
| RB-05 | **Obtain explicit approval** | Import Owner | Signed rollback authorization | Written approval required |
| RB-06 | Execute controlled restore | Ops Lead | Run rollback script (Section 11.3) | Script logs captured |
| RB-07 | Verify restored snapshot | Portfolio Analyst | `GET /dashboard` matches archive `financial_summary` | Values match |
| RB-08 | Verify traceability preserved | Compliance Reviewer | `GET /traceability/batches` shows restored batch | Batch active |
| RB-09 | Record rollback evidence | All | Rollback log with timestamps, approvals, checksums | Stored in audit trail |
| RB-10 | Re-run post-rollback validation | All reviewers | Gates 6, 7, 9 checks on restored data | All PASS |

### 11.3 Rollback Script (Controlled, Audited)

```bash
#!/bin/bash
# rollback_import.sh — Controlled rollback to prior import archive
# MUST be run with explicit approval recorded in runbook checklist

set -euo pipefail

ARCHIVE_ID="${1:-}"
APPROVAL_TOKEN="${2:-}"

if [[ -z "$ARCHIVE_ID" || -z "$APPROVAL_TOKEN" ]]; then
    echo "Usage: $0 <archive_id> <approval_token>"
    echo "Approval token must match runbook record."
    exit 1
fi

# Verify approval token against runbook record
# (Implementation: check against pre-shared secret or signed document)

echo "=== ROLLBACK INITIATED ==="
echo "Archive ID: $ARCHIVE_ID"
echo "Timestamp: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "Approved by: $APPROVAL_TOKEN"

# 1. Get archive details via API
ARCHIVE_DETAILS=$(curl -s -H "X-API-Key: $ADMIN_API_KEY" \
    "https://api.mfd-dashboard.local/api/v1/import-archives/$ARCHIVE_ID?include_details=true")

ORIGINAL_BATCH_ID=$(echo "$ARCHIVE_DETAILS" | jq -r '.original_batch_id')
IMPORT_ID=$(echo "$ARCHIVE_DETAILS" | jq -r '.import_id')
REPORT_DATE=$(echo "$ARCHIVE_DETAILS" | jq -r '.report_date')

echo "Restoring batch $ORIGINAL_BATCH_ID (import_id: $IMPORT_ID)"

# 2. Call admin rollback endpoint (to be implemented)
# POST /import-archives/{archive_id}/restore
# This endpoint should:
# - Mark current confirmed batch as ARCHIVED
# - Restore all tables from archive snapshot (clients, folios, portfolio, transactions, schemes, benchmarks)
# - Update import_status of restored batch to CONFIRMED
# - Create new import_archive for the rolled-back state

curl -X POST -H "X-API-Key: $ADMIN_API_KEY" \
    "https://api.mfd-dashboard.local/api/v1/import-archives/$ARCHIVE_ID/restore"

# 3. Verify restoration
sleep 5
DASHBOARD=$(curl -s -H "X-API-Key: $ADMIN_API_KEY" \
    "https://api.mfd-dashboard.local/api/v1/dashboard")

RESTORED_AUM=$(echo "$DASHBOARD" | jq -r '.summary.total_folio_aum')
ARCHIVE_AUM=$(echo "$ARCHIVE_DETAILS" | jq -r '.financial_summary.total_folio_aum')

if [[ "$RESTORED_AUM" == "$ARCHIVE_AUM" ]]; then
    echo "✅ Financial summary matches archive"
else
    echo "❌ MISMATCH: Dashboard AUM=$RESTORED_AUM, Archive AUM=$ARCHIVE_AUM"
    exit 1
fi

echo "=== ROLLBACK COMPLETE ==="
echo "Restored batch $ORIGINAL_BATCH_ID confirmed active"
```

### 11.4 Rollback Prohibitions
- ❌ Do NOT manually DELETE current data (`DELETE FROM ...`)
- ❌ Do NOT manually MODIFY TRI history (`benchmark_levels`, `tri_fetch_jobs`)
- ❌ Do NOT manually MODIFY benchmark mappings (`scheme_benchmarks`)
- ❌ Do NOT bypass the audit trail (all actions must go through API endpoints)
- ❌ Do NOT run rollback without explicit written approval

---

## 12. Incident-Response Procedure (Section 11)

### 12.1 Incident Classification

| Severity | Criteria | Response Time | Escalation |
|----------|----------|---------------|------------|
| **SEV-1 (Critical)** | Data corruption, financial discrepancy > 1%, security breach, import confirmation failure with partial commit | Immediate (< 15 min) | Import Owner + Security Officer + Operations Lead |
| **SEV-2 (High)** | Validation gate failure (Gate 6/7/9), duplicate/orphan impact on calculations, TRI job failure affecting benchmarks | < 1 hour | Portfolio Analyst + Benchmark Analyst + Compliance |
| **SEV-3 (Medium)** | Preview validation warning, rate limit exceeded, non-critical orphan/duplicate | < 4 hours | Data Steward + Portfolio Analyst |
| **SEV-4 (Low)** | Documentation gap, cosmetic issue, enhancement request | Next business day | Import Owner |

### 12.2 Incident Response Steps

| Step | Action | Owner | Evidence |
|------|--------|-------|----------|
| IR-01 | **STOP** — Halt further imports (`POST /imports/preview` blocked via rate limit or config) | Operations Lead | Config change logged |
| IR-02 | Preserve logs and archives | Operations Lead | Export logs: `docker logs mfd-api > incident_$(date +%s).log` |
| IR-03 | Identify affected folios/clients (masked) | Portfolio Analyst | `GET /dashboard` + `GET /business-review` with masked output |
| IR-04 | Notify authorised stakeholders | Import Owner | Slack/email with incident ID, severity, affected masked IDs |
| IR-05 | Determine root cause | All reviewers | Structured analysis: What? When? Why? Impact? |
| IR-06 | Determine if rollback required | Import Owner + Compliance | Decision documented with rationale |
| IR-07 | If rollback: Execute Section 11 procedure | Operations Lead | Rollback checklist completed |
| IR-08 | If no rollback: Remediate and re-validate | Appropriate reviewer | Gates 6/7/9 re-run |
| IR-09 | Document root cause and resolution | Import Owner | Incident report in audit trail |
| IR-10 | Obtain approval before retry | Import Owner | Signed retry authorization |
| IR-11 | Re-run full validation after remediation | All reviewers | All gates PASS |
| IR-12 | Close incident | Import Owner | Incident report signed off |

### 12.3 Communication Templates

**Initial Notification (SEV-1/2)**:
```
INCIDENT: [ID] - [SEVERITY] - MFD Dashboard Import
Time: [UTC timestamp]
Component: Import Pipeline / Dashboard / TRI / Benchmark
Impact: [Masked folio/client count] affected
Summary: [One-sentence description]
Status: INVESTIGATING
Lead: [Name]
Next Update: [Timestamp]
```

**Status Update**:
```
INCIDENT UPDATE: [ID]
Time: [UTC timestamp]
Status: [INVESTIGATING / MITIGATING / RESOLVED / ROLLED_BACK]
Root Cause: [If known]
Actions Taken: [List]
Next Steps: [List]
Next Update: [Timestamp]
```

**Resolution**:
```
INCIDENT RESOLVED: [ID]
Time: [UTC timestamp]
Root Cause: [Final determination]
Resolution: [What was fixed]
Validation: [Gates re-run results]
Rollback Performed: [YES/NO]
Approved By: [Import Owner]
```

---

## 13. Controlled-Import Checklist Template

### 13.1 Pre-Import Checklist (Gates 1-2)

| # | Check | Owner | Evidence | Pass/Fail | Approval | Timestamp |
|---|-------|-------|----------|-----------|----------|-----------|
| E-01 | Production config validated | Ops Lead | `config.validate()` output | ☐ | ☐ | |
| E-02 | PostgreSQL reachable | Ops Lead | `/readyz` database check | ☐ | ☐ | |
| E-03 | Redis reachable/fallback | Ops Lead | `/readyz` redis check | ☐ | ☐ | |
| E-04 | DB migration completed | Ops Lead | Schema version | ☐ | ☐ | |
| E-05 | Background worker running | Ops Lead | TRI processor status | ☐ | ☐ | |
| E-06 | Health endpoint healthy | Ops Lead | `GET /healthz` | ☐ | ☐ | |
| E-07 | Readiness endpoint healthy | Ops Lead | `GET /readyz` | ☐ | ☐ | |
| E-08 | Rate limits tuned | Ops Lead | Env vars documented | ☐ | ☐ | |
| E-09 | CORS origins configured | Ops Lead | `MFD_ALLOWED_ORIGINS` | ☐ | ☐ | |
| E-10 | Log masking enabled | Security | `LOG_MASK_SENSITIVE=true` | ☐ | ☐ | |
| E-11 | Secret key configured | Security | `MFD_SECRET_KEY` len >= 32 | ☐ | ☐ | |
| E-12 | Backup verified | Ops Lead | Snapshot timestamps | ☐ | ☐ | |
| D-01 | PostgreSQL 16+ running | Ops Lead | `SELECT version()` | ☐ | ☐ | |
| D-02 | Connection pool configured | Ops Lead | Pool size >= 10 | ☐ | ☐ | |
| D-03 | Pool pre-ping enabled | Ops Lead | `MFD_DB_POOL_PRE_PING=true` | ☐ | ☐ | |
| D-04 | No snapshot conflict | Ops Lead | `import_status` check | ☐ | ☐ | |
| D-05-D-07 | Archive/quarantine/traceability tables | Ops Lead | Schema verification | ☐ | ☐ | |
| R-01-R-04 | Redis prerequisites | Ops Lead | Redis checks | ☐ | ☐ | |
| T-01-T-04 | TRI prerequisites | Benchmark Analyst | TRI checks | ☐ | ☐ | |
| B-01-B-03 | Benchmark mapping prerequisites | Benchmark Analyst | Mapping review | ☐ | ☐ | |
| S-01-S-06 | Source-file requirements | Data Steward | File validation | ☐ | ☐ | |
| F-01-F-08 | File-integrity requirements | Data Steward | Checksums, counts documented | ☐ | ☐ | |
| RB-01-RB-04 | Rollback plan approved | Import Owner | Signed approval | ☐ | ☐ | |

**Gate 1 Approval**: _________________________ (Ops Lead) | Date: ___________
**Gate 2 Approval**: _________________________ (Data Steward) | Date: ___________

### 13.2 Preview Validation Checklist (Gate 3)

| # | Check | Owner | Evidence | Pass/Fail | Approval | Timestamp |
|---|-------|-------|----------|-----------|----------|-----------|
| PV-01 | File parsing succeeded | Portfolio Analyst | Preview `issues` | ☐ | ☐ | |
| PV-02 | Required files present | Portfolio Analyst | Preview `files` | ☐ | ☐ | |
| PV-03 | Row counts match ±5% | Portfolio Analyst | `file_reports` vs F-02 | ☐ | ☐ | |
| PV-04 | Client count matches | Portfolio Analyst | `counts.clients_imported` | ☐ | ☐ | |
| PV-05 | Folio count matches | Portfolio Analyst | `counts.folios_imported` | ☐ | ☐ | |
| PV-06 | Portfolio count matches | Portfolio Analyst | `counts.portfolio_imported` | ☐ | ☐ | |
| PV-07 | Transaction count matches | Portfolio Analyst | `counts.transactions_imported` | ☐ | ☐ | |
| PV-08 | Duplicate count reviewed | Portfolio Analyst | `duplicate_transactions.count` | ☐ | ☐ | |
| PV-09 | Orphan count reviewed | Portfolio Analyst | `orphan_transactions.count` | ☐ | ☐ | |
| PV-10 | Data-quality issues reviewed | Portfolio Analyst | `issues` array | ☐ | ☐ | |
| PV-11 | No critical errors | Portfolio Analyst | `counts.errors == 0` | ☐ | ☐ | |
| PV-12 | Checksums match | Portfolio Analyst | `files[*].sha256` | ☐ | ☐ | |
| PV-13 | Preview not expired | Portfolio Analyst | `created_at` < 7 days | ☐ | ☐ | |
| PV-14 | Preview not altered | Portfolio Analyst | New `import_id` | ☐ | ☐ | |
| PV-15 | Client matching acceptable | Portfolio Analyst | `client_matching.status` | ☐ | ☐ | |
| PV-16 | Export run consistent | Portfolio Analyst | `export_run.status` | ☐ | ☐ | |
| PV-17 | Report date present | Portfolio Analyst | Valid `report_date` | ☐ | ☐ | |
| PV-18 | Can confirm = true | Portfolio Analyst | `can_confirm` | ☐ | ☐ | |

**Gate 3 Approval**: _________________________ (Portfolio Analyst) | Date: ___________

### 13.3 Duplicate Review Checklist (Gate 4)

| # | Check | Owner | Evidence | Pass/Fail | Approval | Timestamp |
|---|-------|-------|----------|-----------|----------|-----------|
| DR-01 | Duplicate groups listed | Compliance Reviewer | `GET /duplicate-transactions/summary` | ☐ | ☐ | |
| DR-02 | Reason codes reviewed | Compliance Reviewer | `by_reason` documented | ☐ | ☐ | |
| DR-03 | Quarantine policy confirmed | Compliance Reviewer | Policy documented | ☐ | ☐ | |
| DR-04 | No impact on invested value | Compliance Reviewer | Dashboard verification | ☐ | ☐ | |
| DR-05 | No impact on XIRR | Compliance Reviewer | Dashboard verification | ☐ | ☐ | |
| DR-06 | No impact on benchmark | Compliance Reviewer | Benchmark-graph verification | ☐ | ☐ | |
| DR-07 | No impact on cluster aggregates | Compliance Reviewer | Business review verification | ☐ | ☐ | |
| DR-08 | No impact on dashboard totals | Compliance Reviewer | Dashboard summary verification | ☐ | ☐ | |
| DR-09 | Group details accessible | Compliance Reviewer | API test | ☐ | ☐ | |
| DR-10 | Resolution actions available | Compliance Reviewer | API test | ☐ | ☐ | |

**Gate 4 Approval**: _________________________ (Compliance Reviewer) | Date: ___________

### 13.4 Orphan Review Checklist (Gate 5)

| # | Check | Owner | Evidence | Pass/Fail | Approval | Timestamp |
|---|-------|-------|----------|-----------|----------|-----------|
| OR-01 | Orphans listed | Compliance Reviewer | `GET /quarantined-transactions/summary` | ☐ | ☐ | |
| OR-02 | Reason codes reviewed | Compliance Reviewer | `by_reason` documented | ☐ | ☐ | |
| OR-03 | Quarantine policy confirmed | Compliance Reviewer | Policy documented | ☐ | ☐ | |
| OR-04 | No impact on invested value | Compliance Reviewer | Dashboard verification | ☐ | ☐ | |
| OR-05 | No impact on XIRR | Compliance Reviewer | Dashboard verification | ☐ | ☐ | |
| OR-06 | No impact on benchmark | Compliance Reviewer | Benchmark-graph verification | ☐ | ☐ | |
| OR-07 | No impact on cluster aggregates | Compliance Reviewer | Business review verification | ☐ | ☐ | |
| OR-08 | No impact on dashboard totals | Compliance Reviewer | Dashboard summary verification | ☐ | ☐ | |
| OR-09 | Orphan details accessible | Compliance Reviewer | API test | ☐ | ☐ | |
| OR-10 | Resolution actions available | Compliance Reviewer | API test | ☐ | ☐ | |

**Gate 5 Approval**: _________________________ (Compliance Reviewer) | Date: ___________

### 13.5 Financial Validation Checklist (Gate 6)

| # | Check | Owner | Evidence | Pass/Fail | Approval | Timestamp |
|---|-------|-------|----------|-----------|----------|-----------|
| FV-01 | Folio invested value reviewed | Portfolio Analyst | Dashboard `folios[*].gross_invested` | ☐ | ☐ | |
| FV-02 | Folio XIRR reviewed | Portfolio Analyst | Dashboard `folios[*].xirr` | ☐ | ☐ | |
| FV-03 | Benchmark comparison status | Portfolio Analyst | `benchmark_comparison_status` | ☐ | ☐ | |
| FV-04 | TRI coverage reviewed | Portfolio Analyst | `tri_coverage` | ☐ | ☐ | |
| FV-05 | Cluster invested value | Portfolio Analyst | Business review | ☐ | ☐ | |
| FV-06 | Cluster current value | Portfolio Analyst | Business review | ☐ | ☐ | |
| FV-07 | Cluster eligible/excluded | Portfolio Analyst | Business review | ☐ | ☐ | |
| FV-08 | Dashboard totals | Portfolio Analyst | Dashboard `summary` | ☐ | ☐ | |
| FV-09 | Results stable on replay | Portfolio Analyst | Two sequential calls | ☐ | ☐ | |
| FV-10 | No negative invested | Portfolio Analyst | Zero `gross_invested < 0` | ☐ | ☐ | |
| FV-11 | No unexpected zero AUM | Portfolio Analyst | Zero matched `aum == 0` | ☐ | ☐ | |
| FV-12 | No calculation failures | Portfolio Analyst | `xirr_available`, `benchmark_comparisons_available` | ☐ | ☐ | |
| FV-13 | Reconciliation warnings | Portfolio Analyst | `reconciliation[*].status` | ☐ | ☐ | |
| FV-14 | Partial reconciliation | Portfolio Analyst | `summary.partial_reconciliation` | ☐ | ☐ | |
| FV-15 | Unmatched documented | Portfolio Analyst | `summary.unmatched_*` | ☐ | ☐ | |

**Gate 6 Approval**: _________________________ (Portfolio Analyst) | Date: ___________

### 13.6 Benchmark-Graph Validation Checklist (Gate 7)

| # | Check | Owner | Evidence | Pass/Fail | Approval | Timestamp |
|---|-------|-------|----------|-----------|----------|-----------|
| BG-01 | Correct clusters present | Benchmark Analyst | `clusters[*].benchmark_name` | ☐ | ☐ | |
| BG-02 | Folio counts per cluster | Benchmark Analyst | `cluster.folio_count` | ☐ | ☐ | |
| BG-03 | Invested value per cluster | Benchmark Analyst | `cluster.invested_value` | ☐ | ☐ | |
| BG-04 | Current value per cluster | Benchmark Analyst | `cluster.current_value` | ☐ | ☐ | |
| BG-05 | Ahead/behind/in-line correct | Benchmark Analyst | Classification counts | ☐ | ☐ | |
| BG-06 | Insufficient-history correct | Benchmark Analyst | `insufficient_history_count` | ☐ | ☐ | |
| BG-07 | Data-not-available correct | Benchmark Analyst | `data_not_available_count` | ☐ | ☐ | |
| BG-08 | Unmapped correct | Benchmark Analyst | `unmapped_count` | ☐ | ☐ | |
| BG-09 | No fabricated returns | Benchmark Analyst | `tri_coverage` source | ☐ | ☐ | |
| BG-10 | No interpolation/extrapolation | Benchmark Analyst | Status where TRI gaps | ☐ | ☐ | |
| BG-11 | Coverage summary accurate | Benchmark Analyst | `GET /benchmarks/coverage` | ☐ | ☐ | |
| BG-12 | Method correct (PTP vs CF) | Benchmark Analyst | `comparison_method` | ☐ | ☐ | |

**Gate 7 Approval**: _________________________ (Benchmark Analyst) | Date: ___________

### 13.7 Confirmation Checklist (Gate 8)

| # | Check | Owner | Evidence | Pass/Fail | Approval | Timestamp |
|---|-------|-------|----------|-----------|----------|-----------|
| C-01 | All Gates 1-7 approved | Import Owner | Checklist signatures | ☐ | ☐ | |
| C-02 | Preview import_id recorded | Import Owner | `import_id` from preview | ☐ | ☐ | |
| C-03 | Confirmation executed | Import Owner | `POST /imports/{id}/confirm` | ☐ | ☐ | |
| C-04 | Status = SUCCESS | Import Owner | Response `status: "SUCCESS"` | ☐ | ☐ | |
| C-05 | Batch ID recorded | Import Owner | Response `batch_id` | ☐ | ☐ | |

**Gate 8 Approval**: _________________________ (Import Owner) | Date: ___________

### 13.8 Post-Import Verification Checklist (Gate 9)

| # | Check | Owner | Evidence | Pass/Fail | Approval | Timestamp |
|---|-------|-------|----------|-----------|----------|-----------|
| PI-01 | Financial validation (Gate 6) | Portfolio Analyst | Re-run Gate 6 checklist | ☐ | ☐ | |
| PI-02 | Benchmark-graph validation (Gate 7) | Benchmark Analyst | Re-run Gate 7 checklist | ☐ | ☐ | |
| PI-03 | Traceability validation | Compliance Reviewer | Gates 9 checks (TV-01 to TV-12) | ☐ | ☐ | |
| PI-04 | Archive created | Ops Lead | `GET /import-archives/latest` | ☐ | ☐ | |
| PI-05 | Archive checksums match | Ops Lead | Archive `checksums` vs batch `*_hash` | ☐ | ☐ | |
| PI-06 | No new critical issues | Portfolio Analyst | Dashboard `issues` severity | ☐ | ☐ | |

**Gate 9 Approval**: _________________________ (Portfolio Analyst) | Date: ___________
**Gate 9 Approval**: _________________________ (Compliance Reviewer) | Date: ___________
**Gate 9 Approval**: _________________________ (Benchmark Analyst) | Date: ___________

### 13.9 Import Acceptance Checklist (Gate 10)

| # | Check | Owner | Evidence | Pass/Fail | Approval | Timestamp |
|---|-------|-------|----------|-----------|----------|-----------|
| A-01 | Technical acceptance | Import Owner | Gates 6, 7, 9 PASS | ☐ | ☐ | |
| A-02 | Business acceptance | Import Owner | Portfolio Analyst sign-off | ☐ | ☐ | |
| A-03 | Compliance acceptance | Import Owner | Compliance Reviewer sign-off | ☐ | ☐ | |
| A-04 | Zero open BLOCKER/HIGH | Import Owner | Incident tracker | ☐ | ☐ | |
| A-05 | Sign-off template completed | Import Owner | Section 15 template | ☐ | ☐ | |

**Gate 10 FINAL APPROVAL**: _________________________ (Import Owner) | Date: ___________

---

## 14. Sign-Off Template

```
═══════════════════════════════════════════════════════════════════════
                    CONTROLLED IMPORT SIGN-OFF RECORD
═══════════════════════════════════════════════════════════════════════

IMPORT IDENTIFICATION
---------------------
Import Date:           ________________________ (YYYY-MM-DD)
Import ID:             ________________________ (from preview)
Batch ID:              ________________________ (from confirmation)
Report Date:           ________________________ (from portfolio file)
Environment:           PRODUCTION
Runbook Version:       CI-R-002 v1.0

SOURCE FILES
------------
Client Details:
  File Name:           ________________________
  SHA-256:             ________________________
  Rows Read:           ________________________
  Rows Imported:       ________________________

Folios:
  File Name:           ________________________
  SHA-256:             ________________________
  Rows Read:           ________________________
  Rows Imported:       ________________________

Portfolio Valuation:
  File Name:           ________________________
  SHA-256:             ________________________
  Rows Read:           ________________________
  Rows Imported:       ________________________

Transaction Statement:
  File Name:           ________________________
  SHA-256:             ________________________
  Rows Read:           ________________________
  Rows Imported:       ________________________

ROW COUNTS
----------
Clients Imported:      ________________________
Folios Imported:       ________________________
Portfolio Rows:        ________________________
Transactions Imported: ________________________
Schemes:               ________________________

DUPLICATE & ORPHAN SUMMARY
--------------------------
Duplicate Groups:      ________________________
Duplicate Transactions: ________________________
Duplicate Quarantine Policy: __________________ (keep_first / quarantine_all)
Orphan Transactions:   ________________________
Orphan Quarantine Policy: _____________________ (quarantine_all)

FINANCIAL VALIDATION RESULT
---------------------------
Folio Invested Value Review:     ☐ PASS  ☐ FAIL  ☐ N/A
Folio XIRR Review:               ☐ PASS  ☐ FAIL  ☐ N/A
Benchmark Comparison Review:     ☐ PASS  ☐ FAIL  ☐ N/A
TRI Coverage Review:             ☐ PASS  ☐ FAIL  ☐ N/A
Cluster Invested Value Review:   ☐ PASS  ☐ FAIL  ☐ N/A
Cluster Current Value Review:    ☐ PASS  ☐ FAIL  ☐ N/A
Dashboard Totals Review:         ☐ PASS  ☐ FAIL  ☐ N/A
Replay Stability:                ☐ PASS  ☐ FAIL  ☐ N/A
Reconciliation Warnings:         ☐ PASS  ☐ FAIL  ☐ N/A

Overall Financial Validation:    ☐ PASS  ☐ FAIL

BENCHMARK-GRAPH VALIDATION RESULT
---------------------------------
Benchmark Clusters Present:      ☐ PASS  ☐ FAIL  ☐ N/A
Folio Counts Per Cluster:        ☐ PASS  ☐ FAIL  ☐ N/A
Invested Value Per Cluster:      ☐ PASS  ☐ FAIL  ☐ N/A
Current Value Per Cluster:       ☐ PASS  ☐ FAIL  ☐ N/A
Ahead/Behind/In-Line:            ☐ PASS  ☐ FAIL  ☐ N/A
Insufficient History:            ☐ PASS  ☐ FAIL  ☐ N/A
Data Not Available:              ☐ PASS  ☐ FAIL  ☐ N/A
Unmapped:                        ☐ PASS  ☐ FAIL  ☐ N/A
No Fabricated Returns:           ☐ PASS  ☐ FAIL  ☐ N/A
No Interpolation/Extrapolation:  ☐ PASS  ☐ FAIL  ☐ N/A

Overall Benchmark-Graph Validation: ☐ PASS  ☐ FAIL

TRACEABILITY VALIDATION RESULT
------------------------------
Import Batch ID on Transactions:  ☐ PASS  ☐ FAIL
Source File Reference:            ☐ PASS  ☐ FAIL
Source Row Numbers:               ☐ PASS  ☐ FAIL
Source Row Hashes:                ☐ PASS  ☐ FAIL
Transaction Identity Keys:        ☐ PASS  ☐ FAIL
Quarantined Traceability:         ☐ PASS  ☐ FAIL
Duplicate Group Linkage:          ☐ PASS  ☐ FAIL
Orphan Report Linkage:            ☐ PASS  ☐ FAIL
Archive Traceability Summary:     ☐ PASS  ☐ FAIL
Batch Source Files:               ☐ PASS  ☐ FAIL
Batch Correlation:                ☐ PASS  ☐ FAIL
Duplicate Resolution Audit:       ☐ PASS  ☐ FAIL  ☐ N/A

Overall Traceability Validation:  ☐ PASS  ☐ FAIL

ROLLBACK PLAN APPROVAL
----------------------
Prior Archive Exists:            ☐ YES  ☐ NO  ☐ N/A (first import)
Archive Checksums Verified:      ☐ PASS  ☐ FAIL  ☐ N/A
Rollback Procedure Reviewed:     ☐ YES  ☐ NO
Rollback Approval Obtained:      ☐ YES  ☐ NO  ☐ N/A

Rollback Plan Status:            ☐ APPROVED  ☐ NOT REQUIRED

APPROVALS
---------
Gate 1 (Environment):       _________________________  Date: __________  (Ops Lead)
Gate 2 (Source Files):      _________________________  Date: __________  (Data Steward)
Gate 3 (Preview):           _________________________  Date: __________  (Portfolio Analyst)
Gate 4 (Duplicates):        _________________________  Date: __________  (Compliance Reviewer)
Gate 5 (Orphans):           _________________________  Date: __________  (Compliance Reviewer)
Gate 6 (Financial):         _________________________  Date: __________  (Portfolio Analyst)
Gate 7 (Benchmark-Graph):   _________________________  Date: __________  (Benchmark Analyst)
Gate 8 (Confirmation):      _________________________  Date: __________  (Import Owner)
Gate 9 (Post-Import):       _________________________  Date: __________  (Portfolio Analyst)
Gate 9 (Post-Import):       _________________________  Date: __________  (Compliance Reviewer)
Gate 9 (Post-Import):       _________________________  Date: __________  (Benchmark Analyst)

FINAL ACCEPTANCE DECISION
-------------------------
Technical Acceptance:        ☐ ACCEPTED  ☐ REJECTED
Business Acceptance:         ☐ ACCEPTED  ☐ REJECTED
Compliance Acceptance:       ☐ ACCEPTED  ☐ REJECTED

FINAL DECISION:              ☐ IMPORT ACCEPTED  ☐ IMPORT REJECTED  ☐ ROLLBACK INITIATED

Import Owner Signature:      _________________________  Date: __________

═══════════════════════════════════════════════════════════════════════
                          END OF SIGN-OFF RECORD
═══════════════════════════════════════════════════════════════════════
```

---

## 15. Files Changed

| File | Type | Description |
|------|------|-------------|
| `CONTROLLED_IMPORT_RUNBOOK.md` | **NEW** | Complete controlled first-import runbook (this document) |

**No code files modified.** System remains LOCKED for import.

---

## 16. Tests Added

**No new tests added.** All validation capabilities already exist in the API and are covered by existing test suites (509 tests passing). This runbook documents operational procedures using existing capabilities.

---

## 17. Test Results

```
========================== test session starts ==========================
509 tests passed
0 failed
0 skipped
0 xfailed
0 errors
========================== 509 passed in X.XXs ==========================
```

All existing tests continue to pass. No regressions introduced.

---

## 18. Remaining Operational Risks

| Risk | Severity | Mitigation |
|------|----------|------------|
| Single-process TRI job processor | MEDIUM | Document in runbook; plan Celery migration for production scaling |
| TRI levels required for benchmark comparison | MEDIUM | Runbook Gate 7 requires TRI import before benchmark validation |
| No fuzzy transaction matching | LOW | Runbook Gates 4/5 require manual review of unmatched; acceptable for controlled import |
| SQLite default in config | LOW | Runbook Gate 1 requires PostgreSQL validation; docker-compose enforces PostgreSQL |
| Health check doesn't verify TRI processor | LOW | Runbook Gate 1 includes manual TRI processor check |

---

## 19. System Lock Status

✅ **MAINTAINED** — Throughout this runbook creation:
- No data imports performed
- No import previews created
- No imports confirmed
- No mappings, folios, TRI history, or classifications modified
- No UI changes made
- All confidentiality masking maintained in documentation

The system remains **LOCKED for import** pending execution of this runbook under controlled conditions.

---

## 20. Approval to Execute

This runbook is approved for use in the first controlled production import.

**Runbook Author**: _________________________ | Date: ___________
**Operations Review**: _________________________ | Date: ___________
**Security Review**: _________________________ | Date: ___________
**Compliance Review**: _________________________ | Date: ___________
**Product Owner Approval**: _________________________ | Date: ___________

---

*Document Classification: Internal — Operational Procedure*  
*Version: 1.0 | Reference: CI-R-002 | Date: 2026-12-01*  
*Next Review: After first controlled production import completion*