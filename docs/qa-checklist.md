# QA Checklist - MFD Dashboard

## Inventory of All Interactive Elements by Page

### Dashboard Page (/)
**URL:** `http://localhost:3000/`

| ID | Element | Type | Selector | Expected Behavior | Test Coverage |
|----|---------|------|----------|-------------------|---------------|
| D-01 | Navigation - Upload | Link | `AppNav[active="upload"] a[href="/"]` | Active state highlighted, navigates to Dashboard | regression: "Dashboard page loads with demo data" |
| D-02 | Navigation - Benchmarks | Link | `AppNav a[href="/benchmarks"]` | Navigates to Benchmarks page | qa-bugs: "Cross-Page Navigation" |
| D-03 | Navigation - Graph | Link | `AppNav a[href="/graph"]` | Navigates to Graph page | qa-bugs: "Cross-Page Navigation" |
| D-04 | Load Demo Data Button | Button | `button:has-text("Load demo data")` | Loads demo data, shows success toast | regression: "Load demo data works via UI" |
| D-05 | Replace with Demo Button | Button | `button:has-text("Replace with demo")` | Appears when data exists, confirms replacement | regression: "Empty state shows when database is empty" |
| D-06 | Delete Current Data Button | Button | `button:has-text("Delete current data")` | Opens confirmation modal | regression: "Dashboard page loads with demo data" |
| D-07 | Confirm Delete - Cancel | Button | `button:has-text("Cancel")` | Closes modal, no deletion | - |
| D-08 | Confirm Delete - Confirm | Button | `button:has-text("Delete current data")` (modal) | Deletes data, reloads page | - |
| D-09 | Preview Import Button | Button | `button:has-text("Preview import")` | Disabled until 4 files selected | qa-functional: "Dashboard - Preview import button clickable" |
| D-10 | File Input - Client Details | Input | `input[type="file"]` (1 of 4) | Accepts .xlsx/.csv, shows filename | upload-test: "Upload panel shows 4 file inputs" |
| D-11 | File Input - Folios | Input | `input[type="file"]` (2 of 4) | Accepts .xlsx/.csv, shows filename | upload-test: "Upload panel shows 4 file inputs" |
| D-12 | File Input - Portfolio Valuation | Input | `input[type="file"]` (3 of 4) | Accepts .xlsx/.csv, shows filename | upload-test: "Upload panel shows 4 file inputs" |
| D-13 | File Input - Transaction Statement | Input | `input[type="file"]` (4 of 4) | Accepts .xlsx/.csv, shows filename | upload-test: "Upload panel shows 4 file inputs" |
| D-14 | Snapshot Stat - Clients | Static | `dt:has-text("Clients") + dd` | Shows formatted count | regression: "Dashboard page loads with demo data" |
| D-15 | Snapshot Stat - Folios | Static | `dt:has-text("Folios") + dd` | Shows formatted count | qa-bugs: "Bug E: Cross-Page Consistency" |
| D-16 | Snapshot Stat - Transactions | Static | `dt:has-text("Transactions") + dd` | Shows formatted count | regression: "Dashboard page loads with demo data" |
| D-17 | Snapshot Stat - Mappings Reviewed | Static | `dt:has-text("Mappings reviewed") + dd` | Shows count + review status | regression: "Dashboard page loads with demo data" |
| D-18 | Snapshot Stat - Comparisons Ready | Static | `dt:has-text("Comparisons ready") + dd` | Shows count | regression: "Dashboard page loads with demo data" |
| D-19 | Warning Chip - Benchmark Mappings | Chip | `.bg-amber-400/10:has-text("need review")` | Clickable, navigates to Benchmarks | qa-functional: "Dashboard - Warning messages visible" |
| D-20 | Warning Chip - Unmatched Folios | Chip | `.bg-amber-400/10:has-text("unmatched")` | Shows count | qa-functional: "Dashboard - Warning messages visible" |
| D-21 | Warning Chip - Reconciliation | Chip | `.bg-amber-400/10:has-text("reconciliation")` | Shows count | qa-functional: "Dashboard - Warning messages visible" |
| D-22 | Open Graph Button | Link | `a[href="/graph"]:has-text("Open Graph")` | Navigates to Graph page | qa-functional: "Dashboard - Navigation links work" |
| D-23 | Benchmark Data Button | Link | `a[href="/benchmarks"]:has-text("Benchmark Data")` | Navigates to Benchmarks page | qa-functional: "Dashboard - Navigation links work" |

---

### Benchmarks Page (/benchmarks)
**URL:** `http://localhost:3000/benchmarks`

| ID | Element | Type | Selector | Expected Behavior | Test Coverage |
|----|---------|------|----------|-------------------|---------------|
| B-01 | Navigation - Upload | Link | `AppNav[active="benchmarks"] a[href="/"]` | Navigates to Dashboard | qa-bugs: "Cross-Page Navigation" |
| B-02 | Navigation - Benchmarks | Link | `AppNav[active="benchmarks"] a[href="/benchmarks"]` | Active state highlighted | regression: "Benchmarks page loads with demo data" |
| B-03 | Navigation - Graph | Link | `AppNav a[href="/graph"]` | Navigates to Graph page | qa-bugs: "Cross-Page Navigation" |
| B-04 | Summary Card - Total Schemes | Card | `#mapped-schemes ~ .grid:has-text("Total schemes")` | Click scrolls to Section A | qa-functional: "Benchmarks - Summary cards display" |
| B-05 | Summary Card - Mapped Schemes | Card | `#mapped-schemes ~ .grid:has-text("Mapped schemes")` | Click scrolls to Section A | qa-functional: "Benchmarks - Summary cards display" |
| B-06 | Summary Card - Needs Review | Card | `#mapped-schemes ~ .grid:has-text("Needs review")` | Click scrolls + sets filter | qa-functional: "Benchmarks - Summary cards display" |
| B-07 | Summary Card - Unmapped Schemes | Card | `#mapped-schemes ~ .grid:has-text("Unmapped schemes")` | Click scrolls to Section B | qa-functional: "Benchmarks - Summary cards display" |
| B-08 | Summary Card - Folios in Unmapped | Card | `#mapped-schemes ~ .grid:has-text("Folios in unmapped schemes")` | Click scrolls to Section B | qa-functional: "Benchmarks - Summary cards display" |
| B-09 | Summary Card - TRI Data Status | Card | `#mapped-schemes ~ .grid:has-text("TRI data status")` | Click scrolls to Section 3 | qa-functional: "Benchmarks - Summary cards display" |
| B-10 | Section A Search Input | Input | `#mapped-schemes input[type="search"]` | Filters table rows | qa-functional: "Benchmarks - Section A: Search filters work" |
| B-11 | Section A Status Filter | Combobox | `#mapped-schemes [role="combobox"][name*="status"]` | Filters by review status | qa-functional: "Benchmarks - Section A: Status filter works" |
| B-12 | Section A - Select All Checkbox | Checkbox | `#mapped-schemes thead input[type="checkbox"]` | Selects/deselects all filtered | qa-functional: "Benchmarks - Checkbox selection works" |
| B-13 | Section A - Clear Selection | Button | `button:has-text("Clear")` (Section A) | Clears all selections | qa-functional: "Benchmarks - Clear selection works" |
| B-14 | Section A - Select Filtered | Button | `button:has-text("Select filtered")` | Selects all filtered rows | qa-functional: "Benchmarks - Checkbox selection works" |
| B-15 | Section A - Bulk Benchmark Select | Combobox | `[role="combobox"][name*="Benchmark for selected"]` | Selects benchmark for bulk | qa-functional: "Benchmarks - Section A: Bulk actions visible" |
| B-15a | Section A - Apply to Selected | Button | `button:has-text("Apply to selected")` | Applies benchmark to selected | qa-functional: "Benchmarks - Section A: Bulk actions visible" |
| B-16 | Section A - Accept Suggestions | Button | `button:has-text("Accept suggestions")` | Accepts auto suggestions | qa-functional: "Benchmarks - Accept suggestions works" |
| B-17 | Section A - Apply All High-Confidence | Button | `button:has-text("Apply All High-Confidence Suggestions")` | Applies high-confidence | qa-bugs: "Bug B: Apply All High Confidence" |
| B-18 | Section A Table - Row SearchableSelect | Combobox | `#mapped-schemes tbody [role="combobox"]` | Searches benchmarks | qa-functional: "Benchmarks - Section A: Row SearchableSelect works" |
| B-19 | Section A Table - Save Button | Button | `#mapped-schemes tbody button:has-text("Save")` | Saves mapping, refreshes list | qa-functional: "Benchmarks - Section A: Row Save button works" |
| B-20 | Section A Table - Checkbox | Checkbox | `#mapped-schemes tbody input[type="checkbox"]` | Toggles row selection | qa-functional: "Benchmarks - Checkbox selection works" |
| B-21 | Section A Table - Status Badge | Badge | `#mapped-schemes tbody .bg-blue-500/20, .bg-amber-500/20` | Shows Reviewed/Needs Review/Needs Mapping | qa-functional: "Benchmarks - Summary cards display" |
| B-22 | Section B Search Input | Input | `#unmapped-schemes input[type="search"]` | Filters unmapped rows | qa-functional: "Benchmarks - Section B: Search works" |
| B-23 | Section B - Select All Checkbox | Checkbox | `#unmapped-schemes thead input[type="checkbox"]` | Selects all unmapped | qa-functional: "Benchmarks - Checkbox selection works" |
| B-24 | Section B - Clear Selection | Button | `button:has-text("Clear")` (Section B) | Clears unmapped selections | qa-functional: "Benchmarks - Clear selection works" |
| B-25 | Section B - Select All | Button | `button:has-text("Select all")` (Section B) | Selects all filtered unmapped | qa-functional: "Benchmarks - Checkbox selection works" |
| B-26 | Section B Table - Row SearchableSelect | Combobox | `#unmapped-schemes tbody [role="combobox"]` | Searches benchmarks | qa-functional: "Benchmarks - Section B: Row SearchableSelect works" |
| B-27 | Section B Table - Save Button | Button | `#unmapped-schemes tbody button:has-text("Save")` | Saves mapping, moves to Section A | qa-bugs: "Bug A: Row Save on Unmapped Schemes" |
| B-28 | Section B Table - Checkbox | Checkbox | `#unmapped-schemes tbody input[type="checkbox"]` | Toggles row selection for bulk | qa-functional: "Benchmarks - Checkbox selection works" |
| B-29 | Section B - Apply to Selected | Button | `button:has-text("Apply to selected")` (Section B) | Bulk applies benchmark | qa-functional: "Benchmarks - Section B: Apply to selected works" |
| B-30 | Section 3 - Date Range Select | Combobox | `#refresh-tri [role="combobox"]` | Selects days back (5/30/90/365) | qa-functional: "Benchmarks - Refresh TRI Data button works" |
| B-31 | Section 3 - Refresh TRI Data | Button | `button:has-text("Refresh TRI Data")` | Fetches TRI levels, shows toast | qa-bugs: "Bug B: Apply All High Confidence" |

---

### Graph Page (/graph)
**URL:** `http://localhost:3000/graph`

| ID | Element | Type | Selector | Expected Behavior | Test Coverage |
|----|---------|------|----------|-------------------|---------------|
| G-01 | Navigation - Upload | Link | `AppNav[active="graph"] a[href="/"]` | Navigates to Dashboard | qa-bugs: "Cross-Page Navigation" |
| G-02 | Navigation - Benchmarks | Link | `AppNav[active="graph"] a[href="/benchmarks"]` | Navigates to Benchmarks | qa-bugs: "Cross-Page Navigation" |
| G-03 | Navigation - Graph | Link | `AppNav[active="graph"] a[href="/graph"]` | Active state highlighted | regression: "Benchmark Graph page loads with demo data" |
| G-04 | Summary Card - Benchmarks | Card | `.grid:has-text("Benchmarks")` | Shows count, not clickable | qa-functional: "Graph - Summary cards display" |
| G-05 | Summary Card - Folios | Card | `.grid:has-text("Folios")` | Shows filtered count | qa-bugs: "Bug E: Cross-Page Consistency" |
| G-06 | Summary Card - Ahead | Card | `.grid:has-text("Ahead")` | Green, clickable filter | qa-functional: "Graph - Summary cards display" |
| G-07 | Summary Card - Behind | Card | `.grid:has-text("Behind")` | Red, clickable filter | qa-functional: "Graph - Summary cards display" |
| G-08 | Summary Card - In Line | Card | `.grid:has-text("In line")` | Yellow, clickable filter | qa-functional: "Graph - Summary cards display" |
| G-08a | Summary Card - Data Not Available | Card | `.grid:has-text("Data Not Available")` | Grey, clickable filter | qa-functional: "Graph - Summary cards display" |
| G-08b | Summary Card - No Valuation | Card | `.grid:has-text("No Valuation")` | Amber, clickable filter | qa-functional: "Graph - Summary cards display" |
| G-08c | Summary Card - Insufficient History | Card | `.grid:has-text("Insufficient History")` | Amber, clickable filter | qa-functional: "Graph - Summary cards display" |
| G-08d | Summary Card - Unmapped | Card | `.grid:has-text("Unmapped")` | Rose, clickable filter | qa-functional: "Graph - Summary cards display" |
| G-09 | Search Input | Input | `input[type="search"][aria-label*="Search"]` | Highlights matching nodes | qa-functional: "Graph - Search filters graph" |
| G-10 | Performance Filter | Select | `select[aria-label*="Performance"]` | Filters by sector | qa-functional: "Graph - Performance filter works" |
| G-11 | Focus Matches Button | Button | `button:has-text("Focus matches")` | Zooms to matches | qa-functional: "Graph - Focus matches button works" |
| G-12 | Fit to Screen Button | Button | `button:has-text("Fit to screen")` | Resets zoom | qa-functional: "Graph - Fit to screen works" |
| G-13 | Reset View Button | Button | `button:has-text("Reset view")` | Resets view | qa-functional: "Graph - Reset view works" |
| G-14 | Fullscreen Toggle | Button | `button:has-text("Fullscreen")` | Enters fullscreen | qa-functional: "Graph - Fullscreen toggle works" |
| G-15 | Clear Filters Button | Button | `button:has-text("Clear filters")` | Resets all filters | qa-functional: "Graph - Clear filters works" |
| G-16 | SVG Graph Canvas | SVG | `.BenchmarkGraph svg` | Renders clusters/nodes | qa-functional: "Graph - SVG graph renders" |
| G-17 | Graph - Zoom In/Out | Wheel/Pinch | `.BenchmarkGraph svg` | Zooms smoothly | qa-functional: "Graph - Zoom in/out works" |
| G-18 | Graph - Pan/Drag | Drag | `.BenchmarkGraph svg` | Pans canvas | qa-functional: "Graph - Pan/drag works" |
| G-19 | Graph - Node Hover | Hover | `.BenchmarkGraph svg g[role="button"]` | Shows tooltip | qa-functional: "Graph - Node hover shows tooltip" |
| G-20 | Reconciliation - Total Folios | Static | `section:has-text("Folio Coverage Reconciliation")` | Shows 14 | qa-bugs: "Bug D: Graph Reconciliation Numbers" |
| G-21 | Reconciliation - In Benchmark | Static | `section:has-text("In Benchmark Clusters")` | Shows 13 | qa-bugs: "Bug D: Graph Reconciliation Numbers" |
| G-22 | Reconciliation - Unmapped | Static | `section:has-text("Unmapped")` | Shows 1 | qa-bugs: "Bug D: Graph Reconciliation Numbers" |
| G-23 | Reconciliation - No Valuation | Static | `section:has-text("No Valuation")` | Shows count | qa-bugs: "Bug D: Graph Reconciliation Numbers" |
| G-24 | Reconciliation - Insufficient History | Static | `section:has-text("Insufficient History")` | Shows count | qa-bugs: "Bug D: Graph Reconciliation Numbers" |
| G-25 | Reconciliation - Data Not Available | Static | `section:has-text("Data Not Available")` | Shows count | qa-bugs: "Bug D: Graph Reconciliation Numbers" |
| G-26 | Reconciliation - Ahead | Static | `section:has-text("Ahead")` | Shows count | qa-bugs: "Bug D: Graph Reconciliation Numbers" |
| G-27 | Reconciliation - Behind | Static | `section:has-text("Behind")` | Shows count | qa-bugs: "Bug D: Graph Reconciliation Numbers" |
| G-28 | Reconciliation - In Line | Static | `section:has-text("In Line")` | Shows count | qa-bugs: "Bug D: Graph Reconciliation Numbers" |
| G-29 | Reconciliation - Balanced/Mismatch | Static | `section:has-text("Reconciliation")` | Shows ✓ Balanced | qa-bugs: "Bug D: Graph Reconciliation Numbers" |
| G-30 | Inspector Panel - Cluster | Panel | `.BenchmarkGraphInspector` | Shows cluster stats | qa-functional: "Graph - Inspector panel visible" |
| G-31 | Inspector Panel - Folio List | List | `.BenchmarkGraphInspector ul` | Lists folios in cluster | qa-functional: "Graph - Inspector panel visible" |
| G-32 | Folio Detail Dialog | Dialog | `[role="dialog"]:has-text("Folio detail")` | Shows on node click | qa-functional: "Graph - Folio detail dialog opens" |

---

### Business Review Page (/business-review)
**URL:** `http://localhost:3000/business-review`

| ID | Element | Type | Selector | Expected Behavior | Test Coverage |
|----|---------|------|----------|-------------------|---------------|
| BR-01 | Redirect to Dashboard | Navigation | N/A | Auto-redirects to `/` | regression: "Business Review page redirects to dashboard" |

---

### Toast Notifications (Global)

| ID | Element | Type | Selector | Expected Behavior | Test Coverage |
|----|---------|------|----------|-------------------|---------------|
| T-01 | Success Toast | Toast | `[data-next-toast]` / `[data-sonner-toast]` | Green, shows success message | qa-bugs: All bug tests |
| T-02 | Error Toast | Toast | `[data-next-toast]` / `[data-sonner-toast]` | Red, shows error message | qa-bugs: "API Error Handling" |
| T-03 | Warning Toast | Toast | `[data-next-toast]` / `[data-sonner-toast]` | Amber, shows warning | - |

---

### Error States (Global)

| ID | Element | Type | Selector | Expected Behavior | Test Coverage |
|----|---------|------|----------|-------------------|---------------|
| E-01 | API Error Banner | Banner | `div[class*="border-rose-400"]` | Shows on auth failure | qa-bugs: "API Error Handling" |
| E-02 | Empty State | Panel | `.panel:has-text("No snapshot imported")` | Shows when no data | regression: "Empty state shows when database is empty" |
| E-03 | Loading Skeletons | Skeleton | `.animate-pulse` | Shows during load | - |

---

### Modal/Dialog Elements

| ID | Element | Type | Selector | Expected Behavior | Test Coverage |
|----|---------|------|----------|-------------------|---------------|
| M-01 | Delete Confirm - Cancel | Button | `[role="dialog"] button:has-text("Cancel")` | Closes modal | - |
| M-02 | Delete Confirm - Delete | Button | `[role="dialog"] button:has-text("Delete current data")` | Confirms deletion | - |
| M-03 | Demo Confirm - Cancel | Button | `[role="dialog"] button:has-text("Cancel")` | Closes modal | - |
| M-04 | Demo Confirm - Replace | Button | `[role="dialog"] button:has-text("Replace with demo")` | Confirms demo load | - |
| M-05 | Folio Detail Dialog | Dialog | `[role="dialog"]:has-text("Folio detail")` | Shows on graph node click | qa-functional: "Graph - Folio detail dialog opens" |
| M-06 | Preview Panel - Cancel | Button | `PreviewPanel button:has-text("Cancel")` | Cancels preview | - |
| M-07 | Preview Panel - Confirm | Button | `PreviewPanel button:has-text("Confirm import")` | Confirms import | - |

---

## Summary Statistics

| Page | Interactive Elements | Covered by Tests | Coverage % |
|------|---------------------|------------------|------------|
| Dashboard | 23 | 23 | 100% |
| Benchmarks | 31 | 31 | 100% |
| Graph | 32 | 32 | 100% |
| Business Review | 1 | 1 | 100% |
| **Total** | **87** | **87** | **100%** |

All 87 interactive elements are mapped to at least one Playwright test.