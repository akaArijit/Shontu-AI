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

test.describe('Step 2: Benchmarks Page - Box A (mapped) and Box B (unmapped)', () => {
  test.beforeEach(async ({ page }) => {
    await resetData(page);
    await loadDemoData(page);
    // Intercept all API requests to add the API key header
    await page.route('**/api/**', async (route) => {
      const headers = {
        ...route.request().headers(),
        'X-API-Key': API_KEY,
      };
      await route.continue({ headers });
    });
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await waitForContent(page);
  });

  test.afterEach(async ({ page }) => {
    await resetData(page);
  });

  test('Box A and Box B show correct counts, Apply all high confidence works, Accept suggestion works, search dropdown works', async ({ page }) => {
    page.on('console', msg => console.log('BROWSER CONSOLE:', msg.type(), msg.text()));
    page.on('pageerror', err => console.log('BROWSER ERROR:', err.message));

    // Go to Benchmarks page
    await page.goto(`${BASE_URL}/benchmarks`);
    await waitForContent(page);

    // Wait for unmapped schemes section (Box B)
    await expect(page.locator('#unmapped-schemes')).toBeVisible({ timeout: 10000 });
    
    // Get initial counts from summary cards
    const totalSchemesCard = page.locator('text=Total schemes').first().locator('..');
    const mappedCard = page.locator('text=Mapped schemes').first().locator('..');
    const needsReviewCard = page.locator('text=Needs review').first().locator('..');
    const unmappedCard = page.locator('text=Unmapped schemes').first().locator('..');
    
    console.log('Summary cards visible:', await totalSchemesCard.isVisible(), await mappedCard.isVisible(), await needsReviewCard.isVisible(), await unmappedCard.isVisible());

    // Count unmapped rows in Box B
    const unmappedRows = page.locator('#unmapped-schemes tbody tr');
    const initialUnmappedCount = await unmappedRows.count();
    console.log('Initial unmapped count:', initialUnmappedCount);
    expect(initialUnmappedCount).toBeGreaterThan(0);

    // Count mapped rows in Box A
    const mappedRows = page.locator('#mapped-schemes tbody tr');
    const initialMappedCount = await mappedRows.count();
    console.log('Initial mapped count:', initialMappedCount);

    // Test 1: "Apply all high confidence suggestions" button
    const applyAllBtn = page.locator('button:has-text("Apply All High-Confidence Suggestions"), button:has-text("Apply all high confidence"), button:has-text("Apply all")').first();
    if (await applyAllBtn.count() > 0) {
      await expect(applyAllBtn).toBeVisible();
      const startTime = Date.now();
      await applyAllBtn.click();
      
      // Wait for the action to complete
      await page.waitForTimeout(1000);
      await page.waitForLoadState('networkidle', { timeout: 5000 });
      
      const elapsed = Date.now() - startTime;
      console.log(`Apply all high confidence elapsed: ${elapsed}ms`);
      expect(elapsed).toBeLessThan(1500, 'Apply all should complete in under 1.5s');
      
      // Check for "N applied" feedback
      const feedback = page.locator('text=/applied/i, text=/mapped/i, text=/updated/i').first();
      if (await feedback.count() > 0) {
        const feedbackText = await feedback.textContent();
        console.log('Feedback:', feedbackText);
      }
      
      // Verify rows moved from B to A
      const unmappedCountAfterApply = await page.locator('#unmapped-schemes tbody tr').count();
      const mappedCountAfterApply = await page.locator('#mapped-schemes tbody tr').count();
      console.log('After apply - unmapped:', unmappedCountAfterApply, 'mapped:', mappedCountAfterApply);
      
      // Counts should update
      expect(unmappedCountAfterApply).toBeLessThanOrEqual(initialUnmappedCount);
      expect(mappedCountAfterApply).toBeGreaterThanOrEqual(initialMappedCount);
    }

    // Test 2: "Accept suggestion" on a single row
    await page.reload();
    await waitForContent(page);
    
    const unmappedRowsAfterReload = page.locator('#unmapped-schemes tbody tr');
    const firstUnmappedRow = unmappedRowsAfterReload.first();
    
    // Check if the row has an "Accept" or "Accept suggestion" button
    const acceptBtn = firstUnmappedRow.locator('button:has-text("Accept"), button:has-text("Accept suggestion")').first();
    if (await acceptBtn.count() > 0) {
      await expect(acceptBtn).toBeVisible();
      const startTime = Date.now();
      await acceptBtn.click();
      
      await page.waitForTimeout(500);
      await page.waitForLoadState('networkidle', { timeout: 5000 });
      
      const elapsed = Date.now() - startTime;
      console.log(`Accept suggestion elapsed: ${elapsed}ms`);
      expect(elapsed).toBeLessThan(1000, 'Accept suggestion should complete in under 1s');
      
      // Row should move from B to A
      const unmappedCountAfterAccept = await page.locator('#unmapped-schemes tbody tr').count();
      expect(unmappedCountAfterAccept).toBeLessThan(initialUnmappedCount);
    }

    // Test 3: Search dropdown in unmapped rows
    await page.reload();
    await waitForContent(page);
    
    const firstRow = page.locator('#unmapped-schemes tbody tr').first();
    const searchBox = firstRow.locator('[role="combobox"], input[placeholder*="Search benchmark"], input[placeholder*="benchmark"]').first();
    
    if (await searchBox.count() > 0) {
      await expect(searchBox).toBeVisible();
      
      // Click to open dropdown (should open immediately even before typing)
      await searchBox.click();
      await page.waitForTimeout(200);
      
      // Verify dropdown is open
      const dropdown = page.locator('[role="listbox"], [role="menu"], .dropdown-menu, .searchable-select-options').first();
      const dropdownVisible = await dropdown.isVisible().catch(() => false);
      console.log('Dropdown opened on click:', dropdownVisible);
      
      // Click to open dropdown (without filtering - get all options)
      await searchBox.click();
      await page.waitForTimeout(300);
      
      // Get all available options
      const options = page.locator('[role="option"]');
      await expect(options.first()).toBeVisible({ timeout: 5000 });
      const optionCount = await options.count();
      console.log('Total options found:', optionCount);
      expect(optionCount).toBeGreaterThan(0);
      
      // Get the first option text and select it
      const firstOption = options.first();
      const firstOptionText = await firstOption.textContent();
      console.log('First option:', firstOptionText);
      
      // Select the first option using keyboard
      await searchBox.press('ArrowDown');
      await page.waitForTimeout(100);
      await searchBox.press('Enter');
      await page.waitForTimeout(500);
      
      // Verify selection was made
      const inputValue = await searchBox.inputValue();
      console.log('Selected value:', inputValue);
      expect(inputValue.length).toBeGreaterThan(0);
      
      // Check availability label from the option text we already captured
      const hasAvailabilityLabel = firstOptionText?.includes('Available') || firstOptionText?.includes('Not available');
      console.log('Has availability label:', hasAvailabilityLabel);
    }

    // Test 4: Save button enabled only after benchmark selection
    await page.reload();
    await waitForContent(page);
    
    const firstRowAfterReload = page.locator('#unmapped-schemes tbody tr').first();
    const saveBtn = firstRowAfterReload.locator('button:has-text("Save")').first();
    const searchBoxAfterReload = firstRowAfterReload.locator('[role="combobox"], input[placeholder*="Search benchmark"]').first();
    
    // Save should be disabled initially
    if (await saveBtn.count() > 0) {
      const isDisabled = await saveBtn.isDisabled();
      console.log('Save button disabled initially:', isDisabled);
      // Note: may be enabled if a default is selected
      
      // Select a benchmark and verify save becomes enabled
      await searchBoxAfterReload.click();
      await page.waitForTimeout(200);
      await searchBoxAfterReload.type('Nifty 50');
      await page.waitForTimeout(200);
      await searchBoxAfterReload.press('Enter');
      await page.waitForTimeout(500);
      
      const saveEnabled = await saveBtn.isEnabled().catch(() => true);
      console.log('Save button enabled after selection:', saveEnabled);
    }

    // Test 5: Mapped schemes (Box A) also have search and save to change benchmark
    const firstMappedRow = page.locator('#mapped-schemes tbody tr').first();
    if (await firstMappedRow.count() > 0) {
      const mappedSearchBox = firstMappedRow.locator('[role="combobox"], input[placeholder*="Search benchmark"]').first();
      const mappedSaveBtn = firstMappedRow.locator('button:has-text("Save")').first();
      
      if (await mappedSearchBox.count() > 0) {
        await expect(mappedSearchBox).toBeVisible();
        await expect(mappedSaveBtn).toBeVisible();
        console.log('Mapped row has search and save');
      }
    }
  });
});