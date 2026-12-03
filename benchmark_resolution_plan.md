# Benchmark Resolution Plan for 70 Data Not Available Folios

## Summary
- **67 folios** use CRISIL benchmarks (unsupported by NSE TRI fetcher)
- **3 folios** use Nifty indices where TRI history doesn't go back far enough

---

## 1. CRISIL Hybrid 35+65 — 50 folios

| Property | Value |
|----------|-------|
| Affected folios | 50 |
| Required TRI start | As early as 2017-10-21 (oldest folio) |
| Current TRI start | N/A - not supported |
| Official source provides history? | **Yes** - CRISIL publishes Hybrid 35+65 TRI history |
| Suitable official alternative? | **No** - Do not substitute with equity indices (Nifty 50, Nifty 500, etc.) |
| Manual import possible? | **Yes** - Licensed CRISIL TRI data can be imported via CSV |
| **Recommended resolution** | **Keep Data Not Available** with clear reason: "CRISIL TRI source not connected. Import licensed CRISIL TRI data to enable comparison." |

**Reasoning**: CRISIL Hybrid 35+65 is a hybrid debt-equity index. No Nifty equity benchmark is a valid substitute. The MFD must import licensed CRISIL TRI data.

---

## 2. CRISIL Short Term Bond Index — 16 folios

| Property | Value |
|----------|-------|
| Affected folios | 16 |
| Required TRI start | As early as 2023-06-04 (oldest folio) |
| Current TRI start | N/A - not supported |
| Official source provides history? | **Yes** - CRISIL publishes Short Term Bond Index TRI |
| Suitable official alternative? | **No** - Do not substitute with equity/liquid indices |
| Manual import possible? | **Yes** - Licensed CRISIL TRI data can be imported via CSV |
| **Recommended resolution** | **Keep Data Not Available** with clear reason: "CRISIL TRI source not connected. Import licensed CRISIL TRI data to enable comparison." |

**Reasoning**: This is a pure debt index. No equity benchmark substitute is valid.

---

## 3. CRISIL Liquid Fund Index — 1 folio

| Property | Value |
|----------|-------|
| Affected folios | 1 |
| Required TRI start | 2023-08-23 |
| Current TRI start | N/A - not supported |
| Official source provides history? | **Yes** - CRISIL publishes Liquid Fund Index TRI |
| Suitable official alternative? | **No** - Do not substitute with Nifty Liquid/Arbitrage |
| Manual import possible? | **Yes** - Licensed CRISIL TRI data can be imported via CSV |
| **Recommended resolution** | **Keep Data Not Available** with clear reason: "CRISIL TRI source not connected. Import licensed CRISIL TRI data to enable comparison." |

---

## 4. Nifty 50 TRI — 5 folios

| Property | Value |
|----------|-------|
| Affected folios | 5 |
| Required TRI start | 2018-10 to 2021-11 (before 2021-11-25) |
| Current TRI start | 2021-11-25 |
| Official source provides history? | **Need to verify** - NSE may have data back to ~2018 |
| Suitable official alternative? | N/A - this IS the official benchmark |
| Manual import possible? | Yes - can import older TRI data if available |
| **Recommended resolution** | **Extend local TRI history** if NSE provides pre-2021 data. If not available: Keep Data Not Available with reason "Official TRI history unavailable before 2021-11-25". |

**Action needed**: Test NSE TRI fetcher for date range 2018-01-01 to 2021-11-24.

---

## 5. Nifty 500 TRI — 9 folios

| Property | Value |
|----------|-------|
| Affected folios | 9 |
| Required TRI start | 2018-07 to 2021-11 (before 2021-11-25) |
| Current TRI start | 2021-11-27 |
| Official source provides history? | **Need to verify** - NSE may have data back to ~2018 |
| Suitable official alternative? | N/A - this IS the official benchmark |
| Manual import possible? | Yes - can import older TRI data if available |
| **Recommended resolution** | **Extend local TRI history** if NSE provides pre-2021 data. If not available: Keep Data Not Available with reason "Official TRI history unavailable before 2021-11-27". |

**Action needed**: Test NSE TRI fetcher for date range 2018-01-01 to 2021-11-26.

---

## 6. Nifty Smallcap 250 TRI — 1 folio

| Property | Value |
|----------|-------|
| Affected folios | 1 (client BIRENDRA MAJUMDAR) |
| Required TRI start | 2018-10-09 |
| Current TRI start | 2018-10-09 (already available!) |
| **Actual status** | TRI data EXISTS from 2018-10-09. The folio may still be "Data Not Available" due to a different reason. Need to verify. |

**Action needed**: Check why this folio is still "Data Not Available" despite TRI data existing from required date.

---

## Summary Table

| Benchmark | Folios | Resolution | Action |
|-----------|--------|------------|--------|
| CRISIL Hybrid 35+65 | 50 | Keep Data Not Available | Show "CRISIL TRI source not connected" |
| CRISIL Short Term Bond Index | 16 | Keep Data Not Available | Show "CRISIL TRI source not connected" |
| CRISIL Liquid Fund Index | 1 | Keep Data Not Available | Show "CRISIL TRI source not connected" |
| Nifty 50 TRI | 5 | Test NSE for pre-2021 data | If available: extend; else: keep DNA with reason |
| Nifty 500 TRI | 9 | Test NSE for pre-2021 data | If available: extend; else: keep DNA with reason |
| Nifty Smallcap 250 TRI | 1 | Investigate why still DNA | TRI data exists from required date |

---

## UI Clarity Requirements

For each Data Not Available folio, show precise reason:

1. **CRISIL benchmarks**: "CRISIL TRI source not connected. Import licensed CRISIL TRI data to enable comparison."
2. **Nifty pre-2021 gaps**: "Official TRI history unavailable before [date]."
3. **Nifty Smallcap 250 TRI**: Investigate and show actual reason.

---

## Files to Modify

1. **`client_benchmark.py`** - Add precise reason strings for Data Not Available classification
2. **`benchmark_data.py`** - Test NSE for pre-2021 data; add import capability for CRISIL CSV
3. **`BenchmarkGraphClient.tsx`** - Display precise reason in tooltip/popup
3. **`BenchmarkClient.tsx`** - Show benchmark coverage with limitation notices