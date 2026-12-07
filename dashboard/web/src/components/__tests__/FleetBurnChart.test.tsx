import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { fmtCompact } from '../charts';
import { Lollipop } from '../vizExtra';

describe('Fleet token burn range', () => {
  it.each([[85_000, 6_200], [6_200, 85_000]])('includes a limit of %i and latest sample of %i', (limit, latest) => {
    render(<Lollipop points={[{ value: 10_500, label: 'Earlier' }, { value: latest, label: 'Now' }]}
      limit={limit} format={fmtCompact} testId="burn" />);
    const chart = screen.getByRole('img', { name: 'Samples against the limit' });
    expect(chart).toHaveAttribute('data-y-min', '0');
    expect(Number(chart.getAttribute('data-y-max'))).toBeGreaterThanOrEqual(Math.max(latest, limit));
    for (const [id, attr] of [['burn-latest', 'cy'], ['burn-limit', 'y1']]) {
      const y = Number(screen.getByTestId(id).getAttribute(attr));
      expect(y).toBeGreaterThan(14);
      expect(y).toBeLessThan(260);
    }
  });
});
