# InvestWell Complete Transaction Export - Validation Checklist

**Execute this checklist AFTER obtaining the complete InvestWell transaction export file.**

---

## 📋 Pre-Validation Setup

- [ ] **Backup verified**: Pre-import backup exists at `backups/pre_import_backup_20261128_004959/`
- [ ] **Current state recorded**: 288 transactions, 2,015 folios, import_id=`05b403be803f471799044a3bf08dd488`
- [ ] **InvestWell export obtained**: Complete transaction export file received
- [ ] **File saved locally**: File path recorded: _______________

---

## 1. File Format Validation

### 1.1 File Format
- [ ] **File extension**: `.xlsx` or `.csv` (XLS is **NOT** supported)
- [ ] **File readable**: Opens without corruption in Excel/LibreOffice
- [ ] **Encoding**: UTF-8 (with BOM for CSV) or native XLSX

### 1.2 Required Columns Present
Verify all required columns exist (case-insensitive matching):

| Required Column | Importer Aliases | Present? |
|-----------------|------------------|----------|
| `folio_number` | `FOLIO NO`, `FOLIO NUMBER`, `FOLIO`, `FOLIO ID`, `ACCOUNT NUMBER`, `ACCOUNT NO` | ☐ |
| `scheme_name` | `SCHEME NAME`, `SCHEME`, `FUND NAME`, `MUTUAL FUND NAME`, `PRODUCT NAME` | ☐ |
| `transaction_date` | `TRANSACTION DATE`, `TXN DATE`, `DATE`, `TRADE DATE` | ☐ |
| `transaction_type_raw` | `TXN TYPE`, `TRANSACTION TYPE`, `TYPE` | ☐ |
| `amount` | `TOTAL AMOUNT`, `AMOUNT`, `VALUE`, `TRANSACTION AMOUNT`, `PURCHASE AMOUNT`, `REDEMPTION AMOUNT` | ☐ |
| `units` | `UNITS`, `QUANTITY` | ☐ |
| `nav` | `NAV`, `PRICE`, `NAV APPLICABLE`, `RATE` | ☐ |

### 1.3 Optional Columns (Importer-Derived or Alias-Supported)
These are **NOT required** in source file - importer derives them or accepts aliases:

| Optional Column | Importer Behavior | Source Aliases | Present? |
|-----------------|-------------------|----------------|----------|
| `description` | Accepted via alias | `TXN DESCRIPTION`, `TRANSACTION DESCRIPTION`, `DESCRIPTION`, `REMARKS` | ☐ |
| `source_scheme_name` | Accepted via alias | `SOURCE SCHEME NAME`, `FROM SCHEME`, `SOURCE SCHEME` | ☐ |
| `target_scheme_name` | Accepted via alias | `TARGET SCHEME NAME`, `TO SCHEME`, `TARGET SCHEME` | ☐ |
| `sip_reg_date` | Accepted via alias | `SIP REG DATE`, `SIP REGISTRATION DATE` | ☐ |
| `units` | Required | `UNITS`, `QUANTITY` | ☐ |
| `nav` | Required | `NAV`, `PRICE`, `NAV APPLICABLE`, `RATE` | ☐ |
| `source_scheme_name` | Accepted via alias | `SOURCE SCHEME NAME`, `FROM SCHEME`, `SOURCE SCHEME` | ☐ |
| `target_scheme_name` | Accepted via alias | `TARGET SCHEME NAME`, `TO SCHEME`, `TARGET SCHEME` | ☐ |
| `sip_reg_date` | Accepted via alias | `SIP REG DATE`, `SIP REGISTRATION DATE` | ☐ |
| `client_name` | Accepted via alias | `APPLICANT`, `CLIENT NAME`, `NAME`, `CLIENT`, `INVESTOR NAME` | ☐ |
| `iwell_code` | Accepted via alias | `IWELL CODE`, `IWELLCODE`, `IWELL CODE NO`, `IWELLCODE NO`, `IWELL ID` | ☐ |
| `iwell_code_2` | Accepted via alias | `IWELL CODE 2`, `IWELL CODE2`, `IWELLCODE2`, `IWELL CODE II` | ☐ |
| `app_code` | Accepted via alias | `APP CODE`, `APPCODE`, `APP CODE NO`, `APPLICATION CODE` | ☐ |
| `description` | Accepted via alias | `TXN DESCRIPTION`, `TRANSACTION DESCRIPTION`, `DESCRIPTION`, `REMARKS` | ☐ |
| `source_folio_number` | **Derived internally** from `folio_number` | — | N/A |
| `normalized_folio_number` | **Derived internally** from `folio_number` | — | N/A |
| `source_iwell_code` | **Not a transaction field** | Uses `iwell_code` | N/A |
| `source_client_name` | **Not a transaction field** | Uses `client_name` (alias: `APPLICANT`) | N/A |

- [ ] All required columns present
- [ ] Optional columns mapped via aliases (where present)
- [ ] No extra unknown columns causing issues

---

## 2. Coverage Validation

### 2.1 Folio Coverage
- [ ] **Count distinct folio numbers** in transaction file: ________
- [ ] **Compare against 2,015 folios** in current database
- [ ] **Identify folios with zero transactions**: ________
- [ ] **Identify transaction folios NOT in folios file**: ________

### 2.2 Coverage Analysis
| Metric | Current | Target | Actual |
|--------|---------|--------|--------|
| Total folios in DB | 2,015 | 2,015 | ________ |
| Folios in transaction file | 285 | 2,015 | ________ |
| Folios with zero transactions | 1,730 | 0 | ________ |
| Transaction folios not in folios file | 0 | 0 | ________ |

### 2.3 Expected Improvement
- [ ] **Estimated folios gaining transactions**: ________ (target: ~1,417)
- [ ] **Estimated remaining zero-transaction folios**: ________ (target: ~300)
- [ ] **Reason for remaining gaps**: _________________________

---

## 3. Duplicate Validation

### 3.1 Exact Row Duplicates
- [ ] **Run exact row duplicate detection**: `duplicate_key = tuple(row.values).casefold()`
- [ ] **Count exact duplicates**: ________
- [ ] **Action**: Keep first occurrence, skip subsequent (matches importer behavior)

### 3.2 Business-Key Duplicates
Check for duplicates on business key: `(folio_number, scheme_name, transaction_date, transaction_type, amount, units, nav)`
- [ ] **Count business-key duplicates**: ________
- [ ] **Review each duplicate group**: ☐
- [ ] **Resolve**: Keep most complete row (most fields populated)

### 3.3 Existing 288 Transactions Preservation
- [ ] **Export current 288 transactions** to importer format
- [ ] **Merge with new file** (append, then deduplicate)
- [ ] **Verify 288 not duplicated**: Count after merge = original 288 + new unique
- [ ] **Verify importer deduplication**: Importer keeps first occurrence of exact duplicates

---

## 4. Transaction Type Validation

### 4.1 Raw Type Inventory
List all unique raw transaction types in the file:

| Raw Type | Count | Mapped Type | Status |
|----------|-------|-------------|--------|
| SIP | _____ | sip | ☐ |
| Purchase | _____ | purchase | ☐ |
| Switch In | _____ | switch_in | ☐ |
| Switch Out | _____ | switch_out | ☐ |
| Redemption | _____ | redemption | ☐ |
| Systematic Transfer In | _____ | sip | ☐ |
| Systematic Transfer Out | _____ | switch_out | ☐ |
| Purchase | _____ | purchase | ☐ |
| ... | _____ | _____ | ☐ |

### 4.2 Type Mapping Verification (per importer `classify_transaction` logic)
- [ ] **All types map to**: `purchase`, `sip`, `switch_in`, `switch_out`, `redemption`, or `unknown`
- [ ] **Unknown types count**: ________ (target: 0)
- [ ] **Flag all unknown types** for manual review
- [ ] **SIP aliases**: `sip`, `systematic`, `installment`, `instalment`, `instalments`, `installments`
- [ ] **Purchase aliases**: `purchase`, `subscription`, `subscribe`, `fresh`, `additional`, `lumpsum`, `lump sum`, `investment`, `invest`, `buy`, `bought`, `allotment`
- [ ] **Switch In aliases**: `switch in`, `stp in`, `inward`
- [ ] **Switch Out aliases**: `switch out`, `stp out`, `outward`
- [ ] **Redemption aliases**: `redemption`, `redeem`, `redeemed`, `repurchase`, `withdrawal`, `swp`, `sell`, `sold`, `systematic withdrawal`

---

## 5. Date Validation

### 5.1 Date Parsing
- [ ] **All dates parseable**: ISO (YYYY-MM-DD), DD/MM/YYYY, DD-MM-YYYY, YYYY-MM-DD
- [ ] **Unparseable dates**: ________ (target: 0)

### 5.2 Date Range Validation
- [ ] **Earliest date**: ________ (expected: ~1990s or fund inception)
- [ ] **Latest date**: ________ (expected: ≤ today)
- [ ] **Future dates**: ________ (target: 0)
- [ ] **Dates before 1990**: ________ (flag for review)

### 5.3 Holding Period Consistency
- [ ] **Transaction dates ≤ valuation date** (2026-11-15): ________
- [ ] **Earliest transaction per folio** matches expected holding period: ☐

---

## 6. Financial Validation

### 6.1 Amount Validation
- [ ] **Missing amounts**: ________ (target: 0)
- [ ] **Zero amounts**: ________ (flag for review)
- [ ] **Negative amounts**: ________ (only valid for redemptions)

### 6.2 Units Validation
- [ ] **Missing units**: ________ (target: 0)
- [ ] **Zero units**: ________ (target: 0)
- [ ] **Negative units**: ________ (target: 0)

### 6.3 NAV Validation
- [ ] **Missing NAV**: ________ (target: 0)
- [ ] **Zero/negative NAV**: ________ (target: 0)
- [ ] **NAV outlier check** (>10x median): ________

### 6.4 Amount-Units-NAV Consistency
For each row: `amount ≈ units × nav` (within 1% tolerance)
- [ ] **Inconsistent rows**: ________ (target: 0)
- [ ] **Tolerance threshold**: 1% (0.01)

---

## 7. Scheme Validation

### 7.1 Scheme Name Matching
- [ ] **Transaction scheme names** vs **Folio scheme names** match rate: ________%
- [ ] **Scheme name mismatches**: ________
- [ ] **Normalization issues** (case, spaces, punctuation): ________

### 7.2 Scheme Mapping
- [ ] **All transaction schemes** exist in `schemes` table: ☐
- [ ] **Unmapped schemes**: ________ (target: 0)

---

## 8. Client Validation

### 8.1 Client-Folio Ownership
- [ ] **Transaction client** matches **Folio client**: ________ match rate
- [ ] **Mismatched client-folio pairs**: ________ (target: 0)

### 8.2 Client Identifier Matching
- [ ] **Transaction client identifiers** (IWELL, APP_CODE) match ClientDetails: ☐
- [ ] **Unmatched client transactions**: ________ (target: 0)

---

## 9. Expected Outcome Estimation

### 9.1 Transaction Coverage Projection
| Category | Current | Expected After Import | Notes |
|----------|---------|----------------------|-------|
| Total folios | 2,015 | 2,015 | |
| Folios with transactions | 285 | ________ | Target: ~2,000 |
| Zero-transaction folios | 1,730 | ________ | Target: <100 |
| Insufficient History | 1,420 | ________ | Target: <50 |
| Ahead/Behind/In Line | ~200 | ________ | Target: >1,500 |

### 9.2 Insufficient History Reduction
| Benchmark | Current Insufficient | Expected Recovery | Reason |
|-----------|---------------------|-------------------|--------|
| CRISIL Hybrid 35+65 | ~254 | ________ | TRI import |
| CRISIL Short Term Bond | ~101 | ________ | TRI import |
| CRISIL Liquid Fund | ~29 | ________ | TRI import |
| CRISIL Hybrid 35+65 (missing) | 3 | ________ | No NSE TRI |
| Nifty 50 Value 20 TRI | 16 | ________ | TRI already imported |
| **Total** | **1,420** | **________** | |

---

## 10. Final Go/No-Go Decision

### Go Criteria (ALL must pass)
- [ ] File format valid (XLSX/CSV)
- [ ] All required columns present
- [ ] **≥ 1,800 folios covered** in transaction file (full snapshot threshold)
- [ ] Zero exact duplicates
- [ ] Zero business-key duplicates (or resolved)
- [ ] Zero unknown transaction types
- [ ] Zero invalid dates
- [ ] Zero financial inconsistencies
- [ ] Zero scheme mismatches
- [ ] Zero client-folio mismatches
- [ ] Estimated Insufficient History < 50 after import

### No-Go Criteria (ANY fails = STOP)
- [ ] File unreadable or corrupt
- [ ] Required columns missing
- [ ] **< 1,800 folios covered** (partial coverage = NO-GO for full snapshot)
- [ ] > 10 unknown transaction types
- [ ] > 50 invalid dates
- [ ] > 20 financial inconsistencies
- [ ] > 10 scheme mismatches
- [ ] Estimated Insufficient History > 100

---

## 📝 Validation Report Template

```
Validation Date: ___________
Validator: ___________
File: ___________
File Size: ____ MB
Rows: ________
Distinct Folios: ________

GO / NO-GO: ___________

Notes:
________________________________________________________________
________________________________________________________________
```

---

## 🚫 Pre-Import Confirmation (Before `/imports/{id}/confirm`)

- [ ] Validation checklist **100% complete**
- [ ] All Go criteria met
- [ ] No No-Go criteria triggered
- [ ] Pre-import backup verified at `backups/pre_import_backup_20261128_004959/`
- [ ] Original 4 InvestWell files accessible
- [ ] Rollback plan documented and tested (dry-run)
- [ ] Stakeholder sign-off: ___________

---

**DO NOT PROCEED TO IMPORT UNTIL ALL CHECKLIST ITEMS ARE ✅**