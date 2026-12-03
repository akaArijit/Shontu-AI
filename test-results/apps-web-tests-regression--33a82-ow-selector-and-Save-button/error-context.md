# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: apps\web\tests\regression.spec.ts >> MFD Dashboard Regression Suite >> Benchmarks page loads with demo data and unmapped schemes show selector and Save button
- Location: apps\web\tests\regression.spec.ts:50:3

# Error details

```
Error: page.goto: net::ERR_CONNECTION_REFUSED at http://localhost:3000/
Call log:
  - navigating to "http://localhost:3000/", waiting until "load"

```

# Test source

```ts
  1   | import { test, expect } from '@playwright/test';
  2   | 
  3   | const BASE_URL = 'http://localhost:3000';
  4   | const API_URL = 'http://127.0.0.1:8000';
  5   | 
  6   | // Helper to load demo data via API
  7   | async function loadDemoData(page) {
  8   |   const response = await page.request.post(`${API_URL}/api/v1/demo/load?replace=true`, {
  9   |     headers: { 'X-API-Key': 'mfd_local_dev_key_12345678901234567890123456789012' }
  10  |   });
  11  |   expect(response.ok()).toBeTruthy();
  12  | }
  13  | 
  14  | async function resetData(page) {
  15  |   const response = await page.request.post(`${API_URL}/api/v1/data/reset`, {
  16  |     headers: { 'X-API-Key': 'mfd_local_dev_key_12345678901234567890123456789012' }
  17  |   });
  18  |   expect(response.ok()).toBeTruthy();
  19  | }
  20  | 
  21  | test.describe('MFD Dashboard Regression Suite', () => {
  22  |   test.beforeEach(async ({ page }) => {
  23  |     // Load demo data before each test
  24  |     await loadDemoData(page);
> 25  |     await page.goto(BASE_URL);
      |                ^ Error: page.goto: net::ERR_CONNECTION_REFUSED at http://localhost:3000/
  26  |     await page.waitForLoadState('networkidle');
  27  |   });
  28  | 
  29  |   test.afterEach(async ({ page }) => {
  30  |     // Reset data after each test
  31  |     await resetData(page);
  32  |   });
  33  | 
  34  |   test('Dashboard page loads with demo data', async ({ page }) => {
  35  |     await expect(page.locator('h1')).toContainText('MFD Portfolio Dashboard');
  36  |     // Check for summary cards with data
  37  |     await expect(page.locator('text=Total clients')).toBeVisible();
  38  |     await expect(page.locator('text=Total folios')).toBeVisible();
  39  |     await expect(page.locator('text=Portfolio rows')).toBeVisible();
  40  |   });
  41  | 
  42  |   test('Benchmark Graph page loads with demo data', async ({ page }) => {
  43  |     await page.goto(`${BASE_URL}/graph`);
  44  |     await page.waitForLoadState('networkidle');
  45  |     await expect(page.locator('h1')).toContainText('Benchmark Graph');
  46  |     // Check that benchmark clusters are displayed
  47  |     await expect(page.locator('text=Benchmark clusters')).toBeVisible();
  48  |   });
  49  | 
  50  |   test('Benchmarks page loads with demo data and unmapped schemes show selector and Save button', async ({ page }) => {
  51  |     await page.goto(`${BASE_URL}/benchmarks`);
  52  |     await page.waitForLoadState('networkidle');
  53  |     await expect(page.locator('h1')).toContainText('Benchmark Mapping & Data');
  54  | 
  55  |     // Check unmapped schemes section exists
  56  |     await expect(page.locator('#unmapped-schemes')).toBeVisible();
  57  |     
  58  |     // Check that unmapped schemes have a benchmark selector
  59  |     const unmappedRows = page.locator('#unmapped-schemes tbody tr');
  60  |     const count = await unmappedRows.count();
  61  |     expect(count).toBeGreaterThan(0);
  62  | 
  63  |     // Click "Add benchmark" or "Use suggestion" button on first unmapped row
  64  |     const firstRow = unmappedRows.first();
  65  |     const editButton = firstRow.locator('button:has-text("Add benchmark"), button:has-text("Use suggestion")').first();
  66  |     await expect(editButton).toBeVisible();
  67  |     await editButton.click();
  68  | 
  69  |     // Verify SearchableSelect (benchmark dropdown) appears
  70  |     await expect(firstRow.locator('[role="combobox"], input[placeholder*="Search benchmark"]')).toBeVisible();
  71  | 
  72  |     // Select a benchmark from the dropdown
  73  |     const dropdown = firstRow.locator('[role="combobox"], input[placeholder*="Search benchmark"]').first();
  74  |     await dropdown.click();
  75  |     await page.waitForTimeout(200);
  76  |     // Select first option
  77  |     await page.locator('[role="option"]').first().click();
  78  | 
  79  |     // Verify Save button appears and is enabled
  80  |     const saveButton = firstRow.locator('button:has-text("Save")');
  81  |     await expect(saveButton).toBeVisible();
  82  |     await expect(saveButton).toBeEnabled();
  83  | 
  84  |     // Click Save
  85  |     await saveButton.click();
  86  | 
  87  |     // Wait for the row to update (should move to mapped section)
  88  |     await page.waitForTimeout(1000);
  89  | 
  90  |     // Verify the scheme moved to mapped section (no longer in unmapped)
  91  |     const unmappedCountAfter = await unmappedRows.count();
  92  |     expect(unmappedCountAfter).toBeLessThan(count);
  93  |   });
  94  | 
  95  |   test('Benchmark mapping persists after refresh', async ({ page }) => {
  96  |     await page.goto(`${BASE_URL}/benchmarks`);
  97  |     await page.waitForLoadState('networkidle');
  98  | 
  99  |     // Find an unmapped scheme and map it
  100 |     const unmappedRows = page.locator('#unmapped-schemes tbody tr');
  101 |     const initialCount = await unmappedRows.count();
  102 |     
  103 |     if (initialCount > 0) {
  104 |       const firstRow = unmappedRows.first();
  105 |       const editButton = firstRow.locator('button:has-text("Add benchmark"), button:has-text("Use suggestion")').first();
  106 |       await editButton.click();
  107 |       
  108 |       const dropdown = firstRow.locator('[role="combobox"], input[placeholder*="Search benchmark"]').first();
  109 |       await dropdown.click();
  110 |       await page.waitForTimeout(200);
  111 |       await page.locator('[role="option"]').first().click();
  112 |       
  113 |       const saveButton = firstRow.locator('button:has-text("Save")');
  114 |       await saveButton.click();
  115 |       await page.waitForTimeout(1000);
  116 | 
  117 |       // Refresh the page
  118 |       await page.reload();
  119 |       await page.waitForLoadState('networkidle');
  120 | 
  121 |       // Verify the mapping persisted (unmapped count should be less)
  122 |       const unmappedRowsAfter = page.locator('#unmapped-schemes tbody tr');
  123 |       const countAfter = await unmappedRowsAfter.count();
  124 |       expect(countAfter).toBeLessThan(initialCount);
  125 |     }
```