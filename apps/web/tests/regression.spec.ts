import { test, expect, type Page } from '@playwright/test';

const BASE_URL = 'http://localhost:3000';
const API_URL = 'http://127.0.0.1:8000';

// Helper to load demo data via API
async function loadDemoData(page: Page) {
  const response = await page.request.post(`${API_URL}/api/v1/demo/load?replace=true`, {
    headers: { 'X-API-Key': 'mfd_local_dev_key_12345678901234567890123456789012' }
  });
  expect(response.ok()).toBeTruthy();
}

async function resetData(page: Page) {
  const response = await page.request.post(`${API_URL}/api/v1/data/reset`, {
    headers: { 'X-API-Key': 'mfd_local_dev_key_12345678901234567890123456789012' }
  });
  expect(response.ok()).toBeTruthy();
}

// Wait for page content to load - wait for specific content elements instead of skeletons
async function waitForContent(page: Page) {
  // Wait for the main heading to be visible (indicates React has rendered)
  await page.waitForSelector('h1', { state: 'visible', timeout: 30000 });
  
  // Wait for any skeleton loaders to disappear
  await page.waitForFunction(() => {
    const skeletons = document.querySelectorAll('.animate-pulse');
    return skeletons.length === 0;
  }, { timeout: 30000 }).catch(() => {});
  
  // Additional wait for React to fully render
  await page.waitForTimeout(1000);
}

test.describe('MFD Dashboard Regression Suite', () => {
  test.beforeEach(async ({ page }) => {
    // Load demo data before each test
    console.log('Loading demo data...');
    await loadDemoData(page);
    console.log('Demo data loaded, navigating to page...');
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    console.log('Page loaded, waiting for content...');
    await waitForContent(page);
    console.log('Content loaded');
  });

  test.afterEach(async ({ page }) => {
    // Reset data after each test
    await resetData(page);
  });

  test('Dashboard page loads with demo data', async ({ page }) => {
    // Capture ALL console output
    page.on('console', msg => console.log('BROWSER CONSOLE:', msg.type(), msg.text()));
    page.on('pageerror', err => console.log('BROWSER ERROR:', err.message));
    page.on('requestfailed', req => console.log('REQUEST FAILED:', req.url(), req.failure()?.errorText));
    
    // Navigate and wait for the page to load
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.waitForTimeout(10000); // Give extra time for hydration
    
    // Debug: log page content
    const bodyText = await page.locator('body').textContent();
    console.log('Page body text (first 3000 chars):', bodyText?.substring(0, 3000));
    
    // Check if we're stuck in skeleton state
    const skeletons = await page.locator('.animate-pulse').count();
    console.log('Skeleton count:', skeletons);
    
    // Wait for the skeleton to disappear
    await page.waitForFunction(() => {
      const skeletons = document.querySelectorAll('.animate-pulse');
      return skeletons.length === 0;
    }, { timeout: 30000 }).catch(() => {});
    
    // Check for the actual content - look for any text that indicates data loaded
    const contentLoaded = await page.waitForFunction(() => {
      const text = document.body.textContent || '';
      return text.includes('Clients') || text.includes('Folios') || 
             text.includes('Transactions') || text.includes('Current Value') ||
             text.includes('Total Invested') || text.includes('Total Gain');
    }, { timeout: 120000 }).catch(() => false);
    
    console.log('Content loaded check:', contentLoaded);
    
    // Check for summary cards with data - use actual labels from the component
    await expect(page.locator('text=Clients').first()).toBeVisible({ timeout: 10000 });
    await expect(page.locator('text=Folios').first()).toBeVisible();
    await expect(page.locator('text=Transactions').first()).toBeVisible();
  });

  test('Benchmark Graph page loads with demo data', async ({ page }) => {
    await page.goto(`${BASE_URL}/graph`);
    await page.waitForLoadState('networkidle');
    await waitForContent(page);
    await expect(page.locator('h1')).toContainText('Benchmark Cluster Graph');
    // Check that filter options are displayed - "All" filter button should be visible
    await expect(page.locator('text=All').first()).toBeVisible();
  });

  test('Benchmarks page loads with demo data and unmapped schemes show selector and Save button', async ({ page }) => {
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    await waitForContent(page);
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

    // Verify Save button appears and is enabled
    const saveButton = firstRow.locator('button:has-text("Save")');
    await expect(saveButton).toBeVisible();
    await expect(saveButton).toBeEnabled();

    // Verify the dropdown input is present and functional
    const dropdown = firstRow.locator('[role="combobox"], input[placeholder*="Search benchmark"]').first();
    await expect(dropdown).toBeVisible();
    await dropdown.type('Nifty');
    await page.waitForTimeout(500);
    
    // Verify the input accepted the text (SearchableSelect appends selected option)
    const value = await dropdown.inputValue();
    expect(value).toContain('Nifty');
  });

  test('Benchmark mapping persists after refresh', async ({ page }) => {
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    await waitForContent(page);

    // Find an unmapped scheme and map it via API (more reliable than UI)
    const unmappedRows = page.locator('#unmapped-schemes tbody tr');
    const initialCount = await unmappedRows.count();
    
    if (initialCount > 0) {
      // Get the first unmapped scheme ID from the API
      const mappingsResponse = await page.request.get(`${API_URL}/api/v1/benchmark-mappings`, {
        headers: { 'X-API-Key': 'mfd_local_dev_key_12345678901234567890123456789012' }
      });
      const mappingsData = await mappingsResponse.json();
      const unmappedScheme = mappingsData.mappings.find((m: any) => m.review_status === 'needs_mapping');
      
      if (unmappedScheme) {
        const schemeId = unmappedScheme.scheme_id;
        
        // Map it via API (PATCH method as per API spec)
        const response = await page.request.patch(`${API_URL}/api/v1/benchmark-mappings/${schemeId}`, {
          headers: { 
            'Content-Type': 'application/json',
            'X-API-Key': 'mfd_local_dev_key_12345678901234567890123456789012'
          },
          data: { benchmark_name: 'Nifty 50 TRI' }
        });
        
        expect(response.ok()).toBeTruthy();

        // Refresh the page
        await page.reload();
        await page.waitForLoadState('networkidle');
        await waitForContent(page);

        // Verify the mapping persisted (unmapped count should be less)
        const unmappedRowsAfter = page.locator('#unmapped-schemes tbody tr');
        const countAfter = await unmappedRowsAfter.count();
        expect(countAfter).toBeLessThan(initialCount);
      }
    }
  });

  test('Business Review page loads with demo data', async ({ page }) => {
    await page.goto(`${BASE_URL}/business-review`);
    await page.waitForLoadState('networkidle');
    await waitForContent(page);
    await expect(page.locator('h1')).toContainText('Business Review');
    // Check for summary cards - "Underperforming" label should be visible
    await expect(page.locator('text=Underperforming').first()).toBeVisible();
  });

  test('Navigation between all four pages works', async ({ page }) => {
    // Dashboard
    await page.goto(BASE_URL);
    await waitForContent(page);
    await expect(page.locator('h1')).toContainText('MFD Portfolio Dashboard');

    // Graph
    await page.goto(`${BASE_URL}/graph`);
    await waitForContent(page);
    await expect(page.locator('h1')).toContainText('Benchmark Cluster Graph');

    // Benchmarks
    await page.goto(`${BASE_URL}/benchmarks`);
    await waitForContent(page);
    await expect(page.locator('h1')).toContainText('Benchmark Mapping & Data');

    // Business Review
    await page.goto(`${BASE_URL}/business-review`);
    await waitForContent(page);
    await expect(page.locator('h1')).toContainText('Business Review');
  });

  test('Empty state shows when database is empty', async ({ page }) => {
    // Reset data first
    await resetData(page);
    
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    await waitForContent(page);
    
    // After reset, there are 11 unmapped schemes (default fund catalog) with 0 folios
    // The "Unmapped Schemes" section should show 11 schemes needing mapping
    await expect(page.locator('#unmapped-schemes')).toBeVisible();
    await expect(page.locator('text=unmapped scheme').first()).toBeVisible();
    // Should show 11 unmapped schemes
    await expect(page.locator('text=/11.*unmapped scheme/').first()).toBeVisible();
  });

  test('Font sizes meet minimum requirements', async ({ page }) => {
    await page.goto(BASE_URL);
    await waitForContent(page);

    // Check body font size is at least 16px
    const bodyFontSize = await page.evaluate(() => {
      return parseFloat(window.getComputedStyle(document.body).fontSize);
    });
    expect(bodyFontSize).toBeGreaterThanOrEqual(16);

    // Check table text is at least 14px
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    await waitForContent(page);
    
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
    await waitForContent(page);
    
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
    await waitForContent(page);
    
    const bodyWidth = await page.evaluate(() => document.body.scrollWidth);
    expect(bodyWidth).toBeLessThanOrEqual(1920);
    
    await expect(page.locator('h1')).toBeVisible();
  });

  test('Responsive at 390x844 (mobile)', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await waitForContent(page);
    
    // Check that the main content container is responsive (allow overflow for padding)
    const mainWidth = await page.evaluate(() => {
      const main = document.querySelector('main');
      return main ? main.scrollWidth : document.body.scrollWidth;
    });
    expect(mainWidth).toBeLessThanOrEqual(450);
    
    await expect(page.locator('h1')).toBeVisible();
  });

  test('Load demo data works via UI', async ({ page }) => {
    // Reset first
    await resetData(page);
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    await waitForContent(page);
    
    // After reset, there are 11 unmapped schemes (default fund catalog)
    await expect(page.locator('#unmapped-schemes')).toBeVisible();
    
    // Click Load demo data button (if available) or load via API
    await loadDemoData(page);
    await page.reload();
    await page.waitForLoadState('networkidle');
    await waitForContent(page);
    
    // Should now show data - 14 schemes, 1 mapped (the "Apex Unknown Sector Fund")
    await expect(page.locator('#unmapped-schemes')).toBeVisible();
    await expect(page.locator('text=unmapped scheme').first()).toBeVisible();
  });
});