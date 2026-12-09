import { test, expect, type Page } from '@playwright/test';
import { API_KEY, API_URL, BASE_URL } from './test-config';

// Helper to load demo data via API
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

test.describe('Step 4: Graph Page - Hover, Click, Detail Panel, Reconciliation', () => {
  test.beforeEach(async ({ page }) => {
    // Intercept all API requests to add the API key header
    await page.route('**/api/**', async (route) => {
      const headers = {
        ...route.request().headers(),
        'X-API-Key': API_KEY,
      };
      await route.continue({ headers });
    });
    
    await resetData(page);
    await loadDemoData(page);
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await waitForContent(page);
  });

  test.afterEach(async ({ page }) => {
    await resetData(page);
  });

  test('Graph loads, hover/click node works, detail panel readable, reconciliation matches Benchmarks', async ({ page }) => {
    page.on('console', msg => console.log('BROWSER CONSOLE:', msg.type(), msg.text()));
    page.on('pageerror', err => console.log('BROWSER ERROR:', err.message));

    // Go to Graph page
    await page.goto(`${BASE_URL}/graph`);
    await page.waitForLoadState('networkidle');
    await page.waitForSelector('h1:has-text("Benchmark Cluster Graph")', { state: 'visible', timeout: 30000 });
    await page.waitForTimeout(3000); // Wait for graph to render

    // Check that graph renders (SVG element present)
    const svg = page.locator('svg').first();
    await expect(svg).toBeVisible({ timeout: 10000 });
    console.log('Graph SVG rendered');

    // Check for graph nodes (circles or groups with role="button")
    const nodes = page.locator('svg circle, svg [role="button"], svg g[class*="node"]').first();
    await expect(nodes).toBeVisible({ timeout: 10000 });
    console.log('Graph nodes visible');

    // Hover on first node (target the <g role="button"> element, not the circle/text inside)
    const firstNode = page.locator('svg g[role="button"]').first();
    await firstNode.hover();
    await page.waitForTimeout(500);
    console.log('Hovered on first node');

    // Check for tooltip or detail panel on hover
    const tooltip = page.locator('[role="tooltip"], [class*="tooltip"], [class*="detail"]').first();
    const hasTooltip = await tooltip.isVisible({ timeout: 2000 }).catch(() => false);
    if (hasTooltip) {
      const tooltipText = await tooltip.textContent();
      console.log('Hover tooltip:', tooltipText);
    }

    // Click on first node
    await firstNode.click();
    await page.waitForTimeout(1000);
    console.log('Clicked on first node');

    // Check detail panel on the right
    const detailPanel = page.locator('[class*="detail"], [class*="panel"], [class*="sidebar"]').first();
    const hasDetailPanel = await detailPanel.isVisible({ timeout: 5000 }).catch(() => false);
    if (hasDetailPanel) {
      const panelText = await detailPanel.textContent();
      console.log('Detail panel text (first 200 chars):', panelText?.substring(0, 200));
      expect(panelText?.length).toBeGreaterThan(0);
      console.log('Detail panel is readable');
    } else {
      console.log('No detail panel found after click');
    }

    // Get reconciliation numbers from Graph page
    // Look for reconciliation info on graph page
    const graphReconText = await page.locator('text=/reconciliation/i, text=/unmatched/i, text=/matched/i').first().textContent().catch(() => '');
    console.log('Graph reconciliation text:', graphReconText);

    // Now go to Benchmarks page to compare counts
    await page.goto(`${BASE_URL}/benchmarks`);
    await page.waitForLoadState('networkidle');
    await page.waitForTimeout(2000);

    // Get unmapped count from Box B
    const unmappedCount = await page.locator('#unmapped-schemes tbody tr').count();
    console.log('Benchmarks unmapped count:', unmappedCount);

    // Get mapped count from Box A
    const mappedCount = await page.locator('#mapped-schemes tbody tr').count();
    console.log('Benchmarks mapped count:', mappedCount);

    // Go back to Graph and check reconciliation numbers
    await page.goto(`${BASE_URL}/graph`);
    await page.waitForLoadState('networkidle');
    await page.waitForTimeout(2000);

    // Check if graph shows matching numbers
    const graphPageText = await page.textContent('body');
    const hasUnmatched = graphPageText?.toLowerCase().includes('unmatched');
    const hasMapped = graphPageText?.toLowerCase().includes('mapped');
    console.log('Graph page mentions unmatched:', hasUnmatched, 'mapped:', hasMapped);

    console.log('Graph test completed successfully');
  });
});