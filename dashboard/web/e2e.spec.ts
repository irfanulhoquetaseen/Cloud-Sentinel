import { test, expect } from '@playwright/test';

test.describe('Dashboard Smoke E2E Tests', () => {
  test('renders topbar, left navigation, and redirects to /fleet', async ({ page }) => {
    await page.goto('/');
    await expect(page).toHaveURL(/.*\/fleet/);

    // Verify TopBar
    await expect(page.getByText('CloudSentinel')).toBeVisible();
    await expect(page.getByTestId('demo-mode-badge')).toBeVisible();

    // Verify Navigation Links
    await expect(page.getByRole('link', { name: /Fleet Overview/i })).toBeVisible();
    await expect(page.getByRole('link', { name: /Approvals Inbox/i })).toBeVisible();
    await expect(page.getByRole('link', { name: /Incidents Replay/i })).toBeVisible();
    await expect(page.getByRole('link', { name: /Cost & ROI/i })).toBeVisible();
  });

  test('navigates to approvals inbox and displays panels', async ({ page }) => {
    await page.goto('/approvals');
    await expect(page.getByRole('heading', { name: 'Approvals Inbox' })).toBeVisible();
    await expect(page.getByText(/Tool call requests/i)).toBeVisible();
  });

  test('navigates to cost & roi and displays metrics', async ({ page }) => {
    await page.goto('/cost');
    await expect(page.getByRole('heading', { name: 'Cost & ROI' })).toBeVisible();
    await expect(page.getByText('Economic Return Summary')).toBeVisible();
  });
});

test('shows a wake-up message until the API is ready and then loads the fleet', async ({ page }) => {
  let ready = false;
  let fleetRequests = 0;
  await page.route('**/v1/fleet', (route) => {
    fleetRequests++;
    return route.continue();
  });
  await page.route('**/v1/health', (route) => ready
    ? route.continue()
    : route.fulfill({ status: 503, body: 'Starting the demo server' }));
  await page.goto('/fleet');
  await expect(page.getByText('Waking up the demo server (up to ~1 min)…', { exact: true })).toBeVisible();
  await expect(page.getByTestId('connection-lost')).toHaveCount(0);
  expect(fleetRequests).toBe(0);
  ready = true;
  await expect(page.getByRole('heading', { name: 'Fleet Overview' })).toBeVisible();
  await expect(page.getByTestId('fleet-agent-grid')).toBeVisible();
  await expect(page.getByText('Waking up the demo server (up to ~1 min)…', { exact: true })).toHaveCount(0);
});

test('explains metrics on hover and keyboard focus', async ({ page }) => {
  await page.goto('/fleet');
  const savings = page.getByTestId('kpi-saved');
  await savings.hover();
  await expect(page.getByRole('tooltip')).toHaveText('Estimated spend or value preserved by circuit breaker interventions.');
  await page.keyboard.press('Escape');
  await expect(page.getByRole('tooltip')).toHaveCount(0);

  await page.goto('/cost');
  await page.getByRole('tab', { name: 'By agent' }).click();
  const column = page.getByRole('columnheader', { name: 'Wasted' }).getByText('Wasted', { exact: true });
  await column.focus();
  await expect(page.getByRole('tooltip')).toHaveText('Spend attributed to loops and unsuccessful work.');
  await page.keyboard.press('Escape');
  await expect(page.getByRole('tooltip')).toHaveCount(0);
});

test.describe('Keyboard-only run', () => {
  test('Tab reaches an agent card and Enter opens its page; J/K and shortcuts hint show in approvals', async ({ page }) => {
    await page.goto('/fleet');
    await expect(page.getByTestId('fleet-agent-grid')).toBeVisible();
    // Tab through the page until an agent card has focus, then open it with Enter
    for (let i = 0; i < 120; i++) {
      await page.keyboard.press('Tab');
      const id = await page.evaluate(() => document.activeElement?.getAttribute('data-testid') ?? '');
      if (id.startsWith('agent-card-')) break;
    }
    const focused = await page.evaluate(() => document.activeElement?.getAttribute('data-testid') ?? '');
    expect(focused).toMatch(/^agent-card-/);
    await page.keyboard.press('Enter');
    await expect(page).toHaveURL(/\/agents\//);

    await page.goto('/approvals');
    await expect(page.getByLabel('Keyboard shortcuts')).toBeVisible();
    await page.keyboard.press('j');
    await page.keyboard.press('k');
  });
});

test('Fleet Graph shows cyclic calls and keeps its nodes in view after resizing', async ({ page }) => {
  await page.setViewportSize({ width: 1920, height: 1080 });
  await page.routeWebSocket('**/v1/stream', (socket) => socket.close());
  await page.route('**/v1/fleet', (route) => route.fulfill({
    json: { agents: [
      { agent_id: 'alpha', state: 'healthy' },
      { agent_id: 'beta', state: 'paused', last_verdict: {
        action: 'PAUSE', pattern: 'infinite_loop', reason: 'Calls orders in a cycle.',
      } },
    ] },
  }));
  await page.route('**/v1/graph?*', (route) => route.fulfill({
    json: {
      nodes: [
        { id: 'alpha', kind: 'agent', label: 'alpha' },
        { id: 'beta', kind: 'agent', label: 'beta' },
        { id: 'tool:orders', kind: 'tool', label: 'orders' },
        { id: 'model:demo', kind: 'model', label: 'demo' },
      ],
      edges: [
        { source: 'alpha', target: 'tool:orders', count: 36, in_cycle: true },
        { source: 'beta', target: 'tool:orders', count: 35, in_cycle: true },
        { source: 'beta', target: 'model:demo', count: 36, in_cycle: true },
      ],
    },
  }));
  await page.goto('/graph');
  const canvas = page.getByTestId('fleet-graph-canvas');
  await expect(page.getByTestId('fleet-graph-cycles')).toHaveText('1 cyclic edge: beta → tool:orders');
  const count = canvas.getByText('35 calls', { exact: true });
  await expect(count).toBeHidden();
  const connection = canvas.getByRole('group', { name: 'beta to tool:orders, 35 calls' });
  await connection.focus();
  await expect(count).toBeVisible();
  await page.getByRole('heading', { name: 'Fleet Graph' }).click();
  await expect(count).toBeHidden();
  await expect.poll(async () => {
    const point = await connection.locator('.react-flow__edge-interaction').evaluate((node: SVGPathElement) => {
      const { x, y } = node.getPointAtLength(24);
      const screen = new DOMPoint(x, y).matrixTransform(node.getScreenCTM()!);
      return { x: screen.x, y: screen.y };
    });
    await page.mouse.move(point.x, point.y);
    return count.isVisible();
  }).toBe(true);
  await page.mouse.move(0, 0);
  const edges = canvas.locator('.react-flow__edge-path');
  await expect(edges).toHaveCount(3);
  await expect(connection.locator('.react-flow__edge-path')).toHaveCSS('stroke-dasharray', '7px, 4px');
  for (const name of ['alpha to tool:orders, 36 calls', 'beta to model:demo, 36 calls']) {
    await expect(canvas.getByRole('group', { name }).locator('.react-flow__edge-path')).toHaveCSS('stroke-dasharray', 'none');
  }
  await expect(canvas.getByText('beta', { exact: true })).toBeVisible();

  await page.setViewportSize({ width: 960, height: 800 });
  await expect.poll(() => canvas.evaluate((element) => {
    const bounds = element.getBoundingClientRect();
    const nodes = [...element.querySelectorAll('.react-flow__node')];
    return nodes.length > 0 && nodes.every((node) => {
      const rect = node.getBoundingClientRect();
      return rect.left >= bounds.left - 1 && rect.right <= bounds.right + 1
        && rect.top >= bounds.top - 1 && rect.bottom <= bounds.bottom + 1;
    });
  })).toBe(true);
  await connection.focus();
  await expect(count).toBeInViewport();
  await expect(canvas.locator('.react-flow__edge-text:visible')).toHaveCount(1);
});

test('idle Fleet offers one demo action and keeps live spend in the budget', async ({ page }) => {
  await page.route('**/v1/roi', async (route) => {
    const response = await route.fetch();
    const roi = { ...await response.json(), saved_usd: 0, interventions: 0 };
    await route.fulfill({ response, json: roi });
  });
  await page.goto('/fleet');
  await expect(page.getByRole('region', { name: 'Try the demo' })).toBeVisible();
  const run = page.getByRole('button', { name: 'Run the 3 AM demo' });
  await expect(run).toHaveCount(1);
  await expect(page.getByTestId('kpi-saved')).toHaveCount(0);
  await expect(page.getByRole('region', { name: 'Budget' })).toContainText('Spent');
  await run.click();
  await expect(page.getByRole('dialog', { name: /3 AM incident/ })).toBeVisible();
});
