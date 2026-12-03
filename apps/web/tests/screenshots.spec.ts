import { test, expect } from '@playwright/test';

const BASE_URL = 'http://localhost:3000';

const viewports = [
  { name: 'desktop-1366x768', width: 1366, height: 768 },
  { name: 'desktop-1920x1080', width: 1920, height: 1080 },
  { name: 'mobile-390x844', width: 390, height: 844 },
];

const pages = [
  { name: 'dashboard', path: '/' },
  { name: 'graph', path: '/graph' },
  { name: 'benchmarks', path: '/benchmarks' },
  { name: 'business-review', path: '/business-review' },
];

test.describe('Screenshot all pages at all viewports', () => {
  for (const viewport of viewports) {
    for (const page of pages) {
      test(`${page.name} at ${viewport.name}`, async ({ page: pwPage }) => {
        await pwPage.setViewportSize({ width: viewport.width, height: viewport.height });
        await pwPage.goto(`${BASE_URL}${page.path}`);
        await pwPage.waitForLoadState('networkidle');
        await pwPage.waitForTimeout(2000); // Wait for animations
        
        // Wait for content to load
        await pwPage.waitForFunction(() => {
          const skeletons = document.querySelectorAll('.animate-pulse');
          return skeletons.length === 0;
        }, { timeout: 30000 }).catch(() => {});
        
        await pwPage.waitForTimeout(1000);
        
        await pwPage.screenshot({ 
          path: `screenshots/${page.name}-${viewport.name}.png`,
          fullPage: true 
        });
      });
    }
  }
});