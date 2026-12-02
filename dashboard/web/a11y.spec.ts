import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

const routes = ['/fleet', '/agents/beta', '/approvals', '/incidents', '/cost', '/graph', '/settings'];

for (const route of routes) {
  for (const theme of ['light', 'dark']) {
    test(`axe: ${route} in ${theme} mode`, async ({ page }) => {
      await page.addInitScript((value) => localStorage.setItem('cloudsentinel-theme', value), theme);
      await page.goto(route, { waitUntil: 'networkidle' });
      await expect(page.locator('html')).toHaveAttribute('data-theme', theme);
      await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
      const results = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa']).analyze();
      const summary = results.violations.map((v) =>
        `${v.id} (${v.impact}): ${v.nodes.map((n) => `${n.target.join(' ')} → ${n.any[0]?.message ?? ''}`).join(' | ')}`
      );
      expect(summary, summary.join('\n')).toEqual([]);
    });
  }
}
