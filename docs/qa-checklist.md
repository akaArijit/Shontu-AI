# MFD Dashboard QA Checklist

## Pages & Interactive Elements

### 1. Dashboard Page (/)
- [ ] Load demo data button
- [ ] Upload panel: 4 file dropzones (Client Details, Folios, Portfolio Valuation, Transaction Statement)
- [ ] Preview import button
- [ ] Load demo data button
- [ ] Summary cards (Clients, Folios, Transactions, etc.)
- [ ] Navigation to Benchmarks, Graph

### 2. Benchmarks Page (/benchmarks)
- [ ] Load demo data (via API call in beforeEach)
- [ ] Summary cards (Total schemes, Mapped schemes, Needs review, Unmapped schemes, Folios in unmapped, TRI data status)
- [ ] Section A: Mapped Schemes & Folios
  - [ ] Search box (scheme, code, benchmark)
  - [ ] Status filter dropdown (All, Needs review, Reviewed)
  - [ ] "Benchmark for selected schemes" searchable select
  - [ ] "Apply to selected" button
  - [ ] "Accept suggestions" button
  - [ ] "Apply All High-Confidence Suggestions" button
  - [ ] Table with columns: Select, Scheme, Folios, Benchmark mapping, Review status, Action
  - [ ] Row-level Save button for mapped schemes
  - [ ] Row-level SearchableSelect for benchmark
  - [ ] Row-level "Use suggestion" button
  - [ ] Row-level "Edit" button
  - [ ] Row-level Save button (when editing)
  - [ ] Row-level suggestion display
- [ ] Section B: Unmapped Schemes & Folios
  - [ ] Search box (scheme, code, suggested benchmark)
  - [ ] "Apply to selected" button (uses first available benchmark)
  - [ ] Table with columns: Select, Scheme, Folios, Benchmark mapping, Action
  - [ ] Row-level SearchableSelect for benchmark
  - [ ] Row-level Save button
  - [ ] Row-level suggestion display
- [ ] Section 3: Refresh TRI Data from NSE
  - [ ] Date range select
  - [ ] Refresh TRI Data button

### 3. Graph Page (/graph)
- [ ] Summary cards (Benchmarks, Folios, Ahead, Behind, In line, Data Not Available, No Valuation, Insufficient History, Unmapped)
- [ ] Search box
- [ ] Performance sector filter dropdown
- [ ] Search box interactions
- [ ] Performance filter dropdown
- [ ] Focus matches button
- [ ] Fit to screen button
- [ ] Reset view button
- [ ] Fullscreen toggle
- [ ] Clear filters button
- [ ] Graph interactions:
  - [ ] Zoom in/out
  - [ ] Pan/drag
  - [ ] Node click (select cluster)
  - [ ] Node hover
  - [ ] Folio click (open detail dialog)
  - [ ] Cluster click
  - [ ] Search box filtering
  - [ ] Performance filter dropdown
  - [ ] Focus matches button
  - [ ] Fit to screen button
  - [ ] Reset view button
  - [ ] Fullscreen toggle
  - [ ] Clear filters button
  - [ ] Legend
- [ ] Graph Inspector panel (right side when not fullscreen)
  - [ ] Cluster info
  - [ ] Folio list
- [ ] Folio Detail Dialog
- [ ] Folio Coverage Reconciliation box
  - [ ] Total Folios
  - [ ] In Benchmark Clusters
  - [ ] Unmapped
  - [ ] No Valuation
  - [ ] Insufficient History
  - [ ] Data Not Available
  - [ ] Ahead
  - [ ] Behind
  - [ ] In Line
  - [ ] Reconciliation (Balanced/Mismatch)
  - [ ] Tooltip/label explaining computation
- [ ] Fullscreen toggle
- [ ] Clear filters button
- [ ] Search box
- [ ] Performance filter dropdown
- [ ] Focus matches button
- [ ] Fit to screen button
- [ ] Reset view button
- [ ] Fullscreen toggle
- [ ] Clear filters button
- [ ] Legend

### 4. Upload Page (/)
- [ ] 4 file dropzones
- [ ] Preview import button
- [ ] Load demo data button
- [ ] File validation feedback

### 4. Business Review Page (/business-review)
- [ ] Redirects to Dashboard

## Bugs to Fix (from task)

### Bug A: Benchmarks page, unmapped schemes - per-row Save button does nothing
- [ ] Reproduce: Type in benchmark search, pick suggestion, press Save
- [ ] Expected: Mapping saved, row leaves unmapped list, success feedback
- [ ] Actual: Nothing happens

### Bug B: "Apply all high confidence suggestions" does nothing
- [ ] Reproduce: Click button
- [ ] Expected: Maps all high-confidence suggestions, shows count, refreshes lists
- [ ] Actual: Nothing happens

### Bug C: "Accept suggestion" on a row does nothing
- [ ] Reproduce: Click "Use suggestion" button
- [ ] Expected: Fills benchmark and saves, updates counts

### Bug D: Graph page "Folio Coverage Reconciliation" box numbers untrustworthy
- [ ] Verify each number source (frontend/API)
- [ ] Check against real data
- [ ] Check behavior when node selected
- [ ] After mapping, numbers update to 14/14/0 without refresh

### Bug E: Cross-page consistency
- [ ] Dashboard, Benchmarks summary cards, Graph stat boxes must agree
- [ ] After mapping change, all three pages reflect it
- [ ] No stale cache

## Edge Cases to Test
- [ ] Empty database
- [ ] Only unmapped schemes
- [ ] Only mapped schemes
- [ ] Scheme with several folios
- [ ] Double-click on Save
- [ ] Saving while offline/API down
- [ ] Very long scheme names
- [ ] Zero values
- [ ] 390px mobile width
- [ ] Refresh after every action
- [ ] Navigate away and back
- [ ] Two tabs open
- [ ] Restart servers (data persists)

## State Tests
- [ ] Refresh after every action
- [ ] Navigate away and back
- [ ] Two tabs open
- [ ] Restart both servers (data persists)

## User-Visible Text
- [ ] Remove technical/placeholder strings
- [ ] Add tooltips for "behind" and "in line" stat boxes
- [ ] Empty-state wording

## Test Suite
- [ ] 24 Playwright tests exist and pass
- [ ] New regression tests added for bugs A-E

## Launcher
- [ ] MFD shortcut works from cold start
- [ ] Stop/start cycle leaves no orphaned processes

## Cleanup
- [ ] Remove stray launcher scripts
- [ ] .gitignore excludes logs/ and screenshots