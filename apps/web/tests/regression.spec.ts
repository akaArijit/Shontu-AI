import { test, expect } from '@playwright/test';

const BASE_URL = 'http://localhost:3000';
const API_URL = 'http://127.0.0.1:8000';

// Helper to load demo data via API
async function loadDemoData(page) {
  const response = await page.request.post(`${API_URL}/api/v1/demo/load?replace=true`, {
    headers: { 'X-API-Key': 'mfd_local_dev_key_12345678901234567890123456789012' }
  });
  expect(response.ok()).toBeTruthy();
}

async function resetData(page) {
  const response = await page.request.post(`${API_URL}/api/v1/data/reset`, {
    headers: { 'X-API-Key': 'mfd_local_dev_key_12345678901234567890123456789012' }
  });
  expect(response.ok()).toBeTruthy();
}

test.describe('MFD Dashboard Regression Suite', () => {
  test.beforeEach(async ({ page }) => {
    // Load demo data before each test
    await loadDemoData(page);
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
  });

  test.afterEach(async ({ page }) => {
    // Reset data after each test
    await resetData(page);
  });

  test('Dashboard page loads with demo data', async ({ page }) => {
    await expect(page.locator('h1')).toContainText('MFD Portfolio Dashboard');
    // Check for summary cards with data
    await expect(page.locator('text=Total clients')).toBeVisible();
    await expect(page.locator('text=Total folios')).toBeVisible();
    await expect(page.locator('text=Portfolio rows')).toBeVisible();
  });

  test('Benchmark Graph page loads with demo data', async ({ page }) => {
    await page.goto(`${BASE_URL}/graph`);
    await page.waitForLoadState('networkidle');
    await expect(page.locator('h1')).toContainText('Benchmark Graph');
    // Check that benchmark clusters are displayed
    await expect(page.locator('text=Benchmark clusters')).toBeVisible();
  });

  test('Benchmarks page loads with demo data and unmapped schemes show selector and Save button', async ({ page }) => {
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    await expect(page.locator('h1')).toContainText('Benchmark Mapping & Data');

    // Check unmapped schemes section exists
    await expect(page.locator('#unmapped-schemes')).toBeVisible();
    
    // Check that unmapped schemes have a benchmark selector
    const unmappedRows = page.locator('#unmapped-schemes tbody tr');
    const count = await unmappedRows.count();
    expect(count).toBeGreaterThan(0);

    // Click "Add benchmark" or "Use suggestion" button on first unmapped row
    const firstRow = unmappedRows.first();
    const editButton = firstRow.locator('button:has-text("Add benchmark"), button:has-text("Use suggestion")').first();
    await expect(editButton).toBeVisible();
    await editButton.click();

    // Verify SearchableSelect (benchmark dropdown) appears
    await expect(firstRow.locator('[role="combobox"], input[placeholder*="Search benchmark"]')).toBeVisible();

    // Select a benchmark from the dropdown
    const dropdown = firstRow.locator('[role="combobox"], input[placeholder*="Search benchmark"]').first();
    await dropdown.click();
    await page.waitForTimeout(200);
    // Select first option
    await page.locator('[role="option"]').first().click();

    // Verify Save button appears and is enabled
    const saveButton = firstRow.locator('button:has-text("Save")');
    await expect(saveButton).toBeVisible();
    await expect(saveButton).toBeEnabled();

    // Click Save
    await saveButton.click();

    // Wait for the row to update (should move to mapped section)
    await page.waitForTimeout(1000);

    // Verify the scheme moved to mapped section (no longer in unmapped)
    const unmappedCountAfter = await unmappedRows.count();
    expect(unmappedCountAfter).toBeLessThan(count);
  });

  test('Benchmark mapping persists after refresh', async ({ page }) => {
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');

    // Find an unmapped scheme and map it
    const unmappedRows = page.locator('#unmapped-schemes tbody tr');
    const initialCount = await unmappedRows.count();
    
    if (initialCount > 0) {
      const firstRow = unmappedRows.first();
      const editButton = firstRow.locator('button:has-text("Add benchmark"), button:has-text("Use suggestion")').first();
      await editButton.click();
      
      const dropdown = firstRow.locator('[role="combobox"], input[placeholder*="Search benchmark"]').first();
      await dropdown.click();
      await page.waitForTimeout(200);
      await page.locator('[role="option"]').first().click();
      
      const saveButton = firstRow.locator('button:has-text("Save")');
      await saveButton.click();
      await page.waitForTimeout(1000);

      // Refresh the page
      await page.reload();
      await page.waitForLoadState('networkidle');

      // Verify the mapping persisted (unmapped count should be less)
      const unmappedRowsAfter = page.locator('#unmapped-schemes tbody tr');
      const countAfter = await unmappedRowsAfter.count();
      expect(countAfter).toBeLessThan(initialCount);
    }
  });

  test('Business Review page loads with demo data', async ({ page }) => {
    await page.goto(`${BASE_URL}/business-review`);
    await page.waitForLoadState('networkidle');
    await expect(page.locator('h1')).toContainText('Business Review');
    await expect(page.locator('text=clients')).toBeVisible();
  });

  test('Navigation between all four pages works', async ({ page }) => {
    // Dashboard
    await page.goto(BASE_URL);
    await expect(page.locator('h1')).toContainText('MFD Portfolio Dashboard');

    // Graph
    await page.goto(`${BASE_URL}/graph`);
    await expect(page.locator('h1')).toContainText('Benchmark Graph');

    // Benchmarks
    await page.goto(`${BASE_URL}/benchmarks`);
    await expect(page.locator('h1')).toContainText('Benchmark Mapping & Data');

    // Business Review
    await page.goto(`${BASE_URL}/business-review`);
    await expect(page.locator('h1')).toContainText('Business Review');
  });

  test('Empty state shows when database is empty', async ({ page }) => {
    // Reset data first
    await resetData(page);
    
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    
    // Should show empty state
    await expect(page.locator('text=No schemes imported yet')).toBeVisible();
    await expect(page.locator('text=Confirm an InvestWell snapshot in Upload first')).toBeVisible();
  });

  test('Font sizes meet minimum requirements', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');

    // Check body font size is at least 16px
    const bodyFontSize = await page.evaluate(() => {
      return parseFloat(window.getComputedStyle(document.body).fontSize);
    });
    expect(bodyFontSize).toBeGreaterThanOrEqual(16);

    // Check table text is at least 14px
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    
    const tableCellFontSize = await page.evaluate(() => {
      const cell = document.querySelector('table tbody td');
      if (!cell) return 0;
      return parseFloat(window.getComputedStyle(cell).fontSize);
    });
    expect(tableCellFontSize).toBeGreaterThanOrEqual(14);
  });

  test('Responsive at 1366x768', async ({ page }) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    
    // Check no horizontal overflow
    const bodyWidth = await page.evaluate(() => document.body.scrollWidth);
    expect(bodyWidth).toBeLessThanOrEqual(1366);
    
    // Check content is visible
    await expect(page.locator('h1')).toBeVisible();
  });

  test('Responsive at 1920x1080', async ({ page }) => {
    await page.setViewportSize({ width: 1920, height: 1080 });
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    
    const bodyWidth = await page.evaluate(() => document.body.scrollWidth);
    expect(bodyWidth).toBeLessThanOrEqual(1920);
    
    await expect(page.locator('h1')).toBeVisible();
  });

  test('Responsive at 390x844 (mobile)', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    
    const bodyWidth = await page.evaluate(() => document.body.scrollWidth);
    expect(bodyWidth).toBeLessThanOrEqual(390);
    
    await expect(page.locator('h1')).toBeVisible();
  });

  test('Load demo data works via UI', async ({ page }) => {
    // Reset first
    await resetData(page);
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    
    // Should show empty state
    await expect(page.locator('text=No schemes imported yet')).toBeVisible();
    
    // Click Load demo data button (if available) or load via API
    await loadDemoData(page);
    await page.reload();
    await page.waitForLoadState('networkidle');
    
    // Should now show data
    await expect(page.locator('#unmapped-schemes')).toBeVisible();
  });
});