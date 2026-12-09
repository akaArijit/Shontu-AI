import { test, expect, type Page } from '@playwright/test';
import { API_KEY, API_URL, BASE_URL } from './test-config';
import * as path from 'path';

// Helper to reset data via API
async function resetData(page: Page) {
  const response = await page.request.post(`${API_URL}/api/v1/data/reset`, {
    headers: { 'X-API-Key': API_KEY }
  });
  expect(response.ok()).toBeTruthy();
}

// Helper to load demo data via API (for setup)
async function loadDemoData(page: Page) {
  const response = await page.request.post(`${API_URL}/api/v1/demo/load?replace=true`, {
    headers: { 'X-API-Key': API_KEY }
  });
  expect(response.ok()).toBeTruthy();
}

// Wait for page content to load
async function waitForContent(page: Page) {
  await page.waitForSelector('h1', { state: 'visible', timeout: 30000 });
  await page.waitForFunction(() => {
    const skeletons = document.querySelectorAll('.animate-pulse');
    return skeletons.length === 0;
  }, { timeout: 30000 }).catch(() => {});
  await page.waitForTimeout(1000);
}

// Get demo file paths
function getDemoFilePath(filename: string): string {
  return path.resolve(__dirname, '..', '..', '..', 'samples', 'investwell_demo', filename);
}

test.describe('Step 1: Upload, Preview, Import Flow', () => {
  test.beforeEach(async ({ page }) => {
    console.log('Setting up test - resetting data...');
    await resetData(page);
    console.log('Loading demo data for test setup...');
    await loadDemoData(page);
    console.log('Demo data loaded, setting API key in localStorage...');
    await page.goto(BASE_URL);
    await page.evaluate((key) => localStorage.setItem('mfd_api_key', key), API_KEY);
    await page.waitForLoadState('networkidle');
    await waitForContent(page);
    console.log('Setup complete');
  });

  test.afterEach(async ({ page }) => {
    await resetData(page);
  });

  test('Upload 4 InvestWell demo files -> preview -> import -> verify data on all 3 pages', async ({ page }) => {
    // Capture console and network for debugging
    page.on('console', msg => console.log('BROWSER CONSOLE:', msg.type(), msg.text()));
    page.on('pageerror', err => console.log('BROWSER ERROR:', err.message));
    page.on('requestfailed', req => console.log('REQUEST FAILED:', req.url(), req.failure()?.errorText));

    // First, reset data to clear any demo data from beforeEach
    console.log('Resetting data...');
    await resetData(page);
    
    // Navigate to Dashboard page (upload page is here)
    await page.goto(BASE_URL);
    await waitForContent(page);

    // Wait for upload area to be visible
    await expect(page.locator('text=Import the four InvestWell files').first()).toBeVisible({ timeout: 10000 });

    // Get file paths
    const clientDetailsPath = getDemoFilePath('demo_client_details.xlsx');
    const foliosPath = getDemoFilePath('demo_folios.xlsx');
    const portfolioPath = getDemoFilePath('demo_portfolio_valuation.xlsx');
    const transactionsPath = getDemoFilePath('demo_transactions.xlsx');

    console.log('Files to upload:', { clientDetailsPath, foliosPath, portfolioPath, transactionsPath });

    // Upload the 4 files
    // Find file inputs and set them
    const fileInputs = page.locator('input[type="file"]');
    await expect(fileInputs).toHaveCount(4, { timeout: 10000 });

    // Upload each file
    await fileInputs.nth(0).setInputFiles(clientDetailsPath);
    await fileInputs.nth(1).setInputFiles(foliosPath);
    await fileInputs.nth(2).setInputFiles(portfolioPath);
    await fileInputs.nth(3).setInputFiles(transactionsPath);

    console.log('Files set, waiting for preview...');

    // Click "Proceed to preview" button
    const previewButton = page.locator('button:has-text("Proceed to preview"), button:has-text("Preview"), button:has-text("Next")').first();
    await expect(previewButton).toBeVisible({ timeout: 10000 });
    
    // Measure preview time
    const previewStart = Date.now();
    await previewButton.click();
    
    // Wait for preview to appear - look for preview content
    await page.waitForSelector('text=Preview', { state: 'visible', timeout: 10000 });
    
    const previewElapsed = Date.now() - previewStart;
    console.log(`Preview elapsed: ${previewElapsed}ms`);
    
    // Assert preview budget: under 500ms
    expect(previewElapsed).toBeLessThan(500, `Preview took ${previewElapsed}ms, expected < 500ms`);

    // Verify preview shows data
    await expect(page.locator('text=Preview').first()).toBeVisible();
    await expect(page.locator('text=clients', { ignoreCase: true }).first()).toBeVisible({ timeout: 5000 });
    await expect(page.locator('text=folios', { ignoreCase: true }).first()).toBeVisible();
    await expect(page.locator('text=portfolio', { ignoreCase: true }).first()).toBeVisible();
    await expect(page.locator('text=transactions', { ignoreCase: true }).first()).toBeVisible();

    // Check for any blocking errors in preview
    const blockingErrors = page.locator('text="Preview has blocking errors"');
    const blockingErrorCount = await blockingErrors.count();
    expect(blockingErrorCount).toBe(0, 'Preview should not have blocking errors for valid demo files');

    // Click Import/Confirm button (in preview panel)
    const importButton = page.locator('button:has-text("Confirm import and replace snapshot"), button:has-text("Saving")').first();
    await expect(importButton).toBeVisible({ timeout: 5000 });
    
    // Check if button is enabled
    const isDisabled = await importButton.isDisabled();
    console.log(`Confirm button disabled: ${isDisabled}`);
    
    // Measure import time
    const importStart = Date.now();
    
    // Listen for the confirm API response
    const confirmResponsePromise = page.waitForResponse(
      response => response.url().includes('/imports/') && response.url().includes('/confirm') && response.request().method() === 'POST',
      { timeout: 15000 }
    );
    
    await importButton.click();
    
    // Wait for the confirm API response
    const confirmResponse = await confirmResponsePromise;
    console.log(`Confirm API status: ${confirmResponse.status()}`);
    const confirmResponseBody = await confirmResponse.json().catch(() => null);
    console.log(`Confirm API response:`, JSON.stringify(confirmResponseBody, null, 2));
    
    // Wait for network idle
    await page.waitForLoadState('networkidle', { timeout: 15000 });
    
    // Check for error messages on page
    const errorMessage = page.locator('text="Could not confirm", text="error", text="422"').first();
    const hasError = await errorMessage.isVisible().catch(() => false);
    if (hasError) {
      const errorText = await errorMessage.textContent();
      console.log(`Error found: ${errorText}`);
    }
    
    // Wait for dashboard data to appear (clients/folios/transactions counts)
    await page.waitForSelector('text=Clients', { state: 'visible', timeout: 15000 });
    await page.waitForSelector('text=Folios', { state: 'visible', timeout: 5000 });
    await page.waitForSelector('text=Transactions', { state: 'visible', timeout: 5000 });
    
    const importElapsed = Date.now() - importStart;
    console.log(`Import elapsed: ${importElapsed}ms`);
    
    // Assert import budget: under 1s for real files
    expect(importElapsed).toBeLessThan(1000, `Import took ${importElapsed}ms, expected < 1000ms`);

    console.log('Import successful!');

    // Verify data appears on Dashboard
    await page.goto(BASE_URL);
    await waitForContent(page);
    
    await expect(page.locator('text=Clients').first()).toBeVisible({ timeout: 10000 });
    await expect(page.locator('text=Folios').first()).toBeVisible();
    await expect(page.locator('text=Transactions').first()).toBeVisible();

    // Get dashboard counts
    const dashboardClients = await page.locator('text=Clients').first().locator('..').textContent();
    const dashboardFolios = await page.locator('text=Folios').first().locator('..').textContent();
    const dashboardTransactions = await page.locator('text=Transactions').first().locator('..').textContent();
    console.log('Dashboard counts:', { dashboardClients, dashboardFolios, dashboardTransactions });

    // Verify data appears on Benchmarks page
    await page.goto(`${BASE_URL}/benchmarks`);
    await waitForContent(page);
    
    await expect(page.locator('#unmapped-schemes')).toBeVisible({ timeout: 10000 });
    const benchmarksUnmapped = await page.locator('text=unmapped scheme', { ignoreCase: true }).count();
    console.log('Benchmarks unmapped count:', benchmarksUnmapped);

    // Verify data appears on Graph page
    await page.goto(`${BASE_URL}/graph`);
    await waitForContent(page);
    
    await expect(page.locator('h1')).toContainText('Benchmark Cluster Graph', { timeout: 10000 });
    console.log('Graph page loaded successfully');

    // Take screenshot for evidence
    await page.screenshot({ path: 'screenshots/final/step1-import-success.png', fullPage: true });
  });
});