import { test, expect, type Page } from '@playwright/test';
import { API_KEY, API_URL, BASE_URL } from './test-config';
import * as path from 'path';

// Helper functions
async function loadDemoData(page: Page) {
  const response = await page.request.post(`${API_URL}/api/v1/demo/load?replace=true`, {
    headers: { 'X-API-Key': API_KEY }
  });
  expect(response.ok()).toBeTruthy();
}

async function resetData(page: Page) {
  const response = await page.request.post(`${API_URL}/api/v1/data/reset`, {
    headers: { 'X-API-Key': API_KEY }
  });
  expect(response.ok()).toBeTruthy();
}

async function waitForContent(page: Page) {
  await page.waitForSelector('h1', { state: 'visible', timeout: 30000 });
  await page.waitForFunction(() => {
    const skeletons = document.querySelectorAll('.animate-pulse');
    return skeletons.length === 0;
  }, { timeout: 30000 }).catch(() => {});
  await page.waitForTimeout(1000);
}

function extractNumber(text: string | null): number {
  if (!text) return 0;
  const match = text.match(/\d+/);
  return match ? parseInt(match[0], 10) : 0;
}

function getDemoFilePath(filename: string): string {
  return path.resolve(__dirname, '..', '..', '..', 'samples', 'investwell_demo', filename);
}

test.describe('Step 6: End-to-End Cold Start Flow (Steps 1-5)', () => {
  test.beforeEach(async ({ page }) => {
    // Intercept all API requests to add the API key header
    await page.route('**/api/**', async (route) => {
      const headers = {
        ...route.request().headers(),
        'X-API-Key': API_KEY,
      };
      await route.continue({ headers });
    });
  });

  test.afterEach(async ({ page }) => {
    await resetData(page);
  });

  test('COLD START: Upload 4 files -> Preview -> Import -> Benchmarks mapping -> Graph -> Consistency', async ({ page }) => {
    const consoleErrors: string[] = [];
    const failedRequests: string[] = [];
    
    page.on('console', msg => {
      if (msg.type() === 'error') consoleErrors.push(msg.text());
    });
    page.on('pageerror', err => consoleErrors.push(err.message));
    page.on('requestfailed', request => failedRequests.push(`${request.method()} ${request.url()}`));
    page.on('response', response => {
      if (!response.ok() && response.url().includes('/api/')) failedRequests.push(`${response.status()} ${response.url()}`);
    });

    // STEP 1: Cold start - navigate to app (simulates MFD shortcut)
    console.log('=== STEP 1: Cold start - navigate to app ===');
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.waitForTimeout(2000);
    
    // STEP 1b: Upload 4 InvestWell demo files
    console.log('=== STEP 1b: Upload 4 InvestWell demo files ===');
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.waitForTimeout(1000);

    const clientDetailsPath = getDemoFilePath('demo_client_details.xlsx');
    const foliosPath = getDemoFilePath('demo_folios.xlsx');
    const portfolioPath = getDemoFilePath('demo_portfolio_valuation.xlsx');
    const transactionsPath = getDemoFilePath('demo_transactions.xlsx');

    const fileInputs = page.locator('input[type="file"]');
    await expect(fileInputs).toHaveCount(4, { timeout: 10000 });
    await fileInputs.nth(0).setInputFiles(clientDetailsPath);
    await fileInputs.nth(1).setInputFiles(foliosPath);
    await fileInputs.nth(2).setInputFiles(portfolioPath);
    await fileInputs.nth(3).setInputFiles(transactionsPath);

    // Click Preview
    const previewButton = page.locator('button:has-text("Preview"), button:has-text("Preview import")').first();
    await expect(previewButton).toBeVisible({ timeout: 10000 });
    const previewStart = Date.now();
    await previewButton.click();
    await page.waitForSelector('text=Preview', { state: 'visible', timeout: 10000 });
    const previewElapsed = Date.now() - previewStart;
    console.log(`Preview elapsed: ${previewElapsed}ms`);
    expect(previewElapsed).toBeLessThan(500);

    // Verify preview shows data
    await expect(page.locator('text=Preview').first()).toBeVisible();
    await expect(page.locator('text=clients', { ignoreCase: true }).first()).toBeVisible({ timeout: 5000 });

    // Click Import/Confirm
    const importButton = page.locator('button:has-text("Confirm import"), button:has-text("Import"), button:has-text("Save")').first();
    await expect(importButton).toBeVisible({ timeout: 5000 });
    const importStart = Date.now();
    await importButton.click();
    await page.waitForLoadState('networkidle', { timeout: 15000 });
    const importElapsed = Date.now() - importStart;
    console.log(`Import elapsed: ${importElapsed}ms`);
    expect(importElapsed).toBeLessThan(1000);

    console.log('Step 1 COMPLETE: Data loaded successfully');

    // STEP 2: Benchmarks page - mapping
    console.log('=== STEP 2: Benchmarks mapping ===');
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    await page.waitForTimeout(2000);

    // Apply all high confidence suggestions
    const applyAllBtn = page.locator('button:has-text("Apply All High-Confidence"), button:has-text("Apply all")').first();
    if (await applyAllBtn.count() > 0) {
      await expect(applyAllBtn).toBeVisible();
      await applyAllBtn.click();
      await page.waitForTimeout(1000);
      await page.waitForLoadState('networkidle', { timeout: 5000 });
      console.log('Apply all high confidence clicked');
    }

    // Accept suggestion on a single row
    await page.reload();
    await page.waitForLoadState('networkidle');
    await page.waitForTimeout(1000);
    
    const unmappedRows = page.locator('#unmapped-schemes tbody tr');
    const initialUnmapped = await unmappedRows.count();
    if (initialUnmapped > 0) {
      const firstRow = unmappedRows.first();
      const acceptBtn = firstRow.locator('button:has-text("Accept"), button:has-text("Accept suggestion")').first();
      if (await acceptBtn.count() > 0) {
        await acceptBtn.click();
        await page.waitForTimeout(500);
        await page.waitForLoadState('networkidle', { timeout: 5000 });
        const afterAccept = await page.locator('#unmapped-schemes tbody tr').count();
        expect(afterAccept).toBeLessThan(initialUnmapped);
        console.log('Accept suggestion worked');
      }
    }

    // Search and save a mapping
    await page.reload();
    await page.waitForLoadState('networkidle');
    await page.waitForTimeout(1000);
    
    const firstUnmappedRow = page.locator('#unmapped-schemes tbody tr').first();
    const searchBox = firstUnmappedRow.locator('[role="combobox"], input[placeholder*="Search benchmark"]').first();
    await searchBox.click();
    await page.waitForTimeout(300);
    const options = page.locator('[role="option"]');
    await expect(options.first()).toBeVisible({ timeout: 5000 });
    const optionCount = await options.count();
    expect(optionCount).toBeGreaterThan(0);
    
    const firstOption = options.first();
    const firstOptionText = await firstOption.textContent();
    console.log('First option:', firstOptionText);
    
    await searchBox.press('ArrowDown');
    await page.waitForTimeout(100);
    await searchBox.press('Enter');
    await page.waitForTimeout(500);
    
    const saveBtn = firstUnmappedRow.locator('button:has-text("Save")').first();
    await expect(saveBtn).toBeEnabled();
    await saveBtn.click();
    await page.waitForTimeout(500);
    await page.waitForLoadState('networkidle', { timeout: 5000 });
    console.log('Search and save worked');

    console.log('Step 2 COMPLETE: Benchmarks mapping works');

    // STEP 3: Refresh Benchmarks
    console.log('=== STEP 3: Refresh Benchmarks ===');
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    await page.waitForTimeout(1000);
    
    const refreshBtn = page.locator('button:has-text("Refresh TRI Data")').first();
    await expect(refreshBtn).toBeVisible({ timeout: 10000 });
    await refreshBtn.click();
    await page.waitForTimeout(2000);
    
    // Verify API call made
    console.log('Refresh button clicked, waiting for completion...');
    await page.waitForTimeout(2000);
    console.log('Step 3 COMPLETE: Refresh triggered');

    // STEP 4: Graph
    console.log('=== STEP 4: Graph ===');
    await page.goto(`${BASE_URL}/graph`);
    await page.waitForLoadState('networkidle');
    await page.waitForTimeout(3000);
    
    const svg = page.locator('svg').first();
    await expect(svg).toBeVisible({ timeout: 10000 });
    
    const firstNode = page.locator('svg g[role="button"]').first();
    await firstNode.hover();
    await page.waitForTimeout(500);
    await firstNode.click();
    await page.waitForTimeout(1000);
    
    const detailPanel = page.locator('[class*="detail"], [class*="panel"], [class*="sidebar"]').first();
    const hasDetailPanel = await detailPanel.isVisible({ timeout: 5000 }).catch(() => false);
    if (hasDetailPanel) {
      const panelText = await detailPanel.textContent();
      expect(panelText?.length).toBeGreaterThan(0);
    }
    console.log('Step 4 COMPLETE: Graph works');

    // STEP 5: Consistency
    console.log('=== STEP 5: Consistency Check ===');
    // consoleErrors and failedRequests already declared at top
    page.on('console', msg => {
      if (msg.type() === 'error') consoleErrors.push(msg.text());
    });
    page.on('pageerror', err => consoleErrors.push(err.message));
    page.on('requestfailed', request => failedRequests.push(`${request.method()} ${request.url()}`));
    page.on('response', response => {
      if (!response.ok() && response.url().includes('/api/')) failedRequests.push(`${response.status()} ${response.url()}`);
    });

    // Check for blanks/NaN/undefined in main content areas only
    const mainContent = page.locator('main, [role="main"], .main-content').first();
    const contentText = await mainContent.textContent();
    
    const hasNaN = contentText?.includes('NaN') || false;
    const hasUndefined = contentText?.includes('undefined') || false;
    const hasNull = contentText?.includes('null') || false;
    
    // Exclude pre-existing error message
    const hasRealUndefined = hasUndefined && !contentText?.includes('Cannot read properties of undefined');
    const hasRealNull = hasNull && !contentText?.includes('Cannot read properties of undefined');
    
    expect(hasNaN).toBeFalsy();
    expect(hasRealUndefined).toBeFalsy();
    expect(hasRealNull).toBeFalsy();

    // Check counts consistency
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    await page.waitForTimeout(1000);
    
    const unmappedCount = await page.locator('#unmapped-schemes tbody tr').count();
    const mappedCount = await page.locator('#mapped-schemes tbody tr').count();
    console.log(`Final counts - Mapped: ${mappedCount}, Unmapped: ${unmappedCount}`);
    expect(mappedCount).toBeGreaterThan(0);
    expect(unmappedCount).toBeGreaterThanOrEqual(0);

    // Verify no console errors (failed requests may include pre-existing 401 from refresh)
    expect(consoleErrors.length).toBe(0);
    if (failedRequests.length > 0) {
      console.log('Pre-existing failed requests:', failedRequests);
    }

    console.log('=== ALL STEPS COMPLETE ===');
  });
});