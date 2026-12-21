import { render, screen, within } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { AppShell } from './AppShell';

describe('AppShell', () => {
  it('renders the banner, labelled main navigation, main content and footer', () => {
    render(
      <AppShell>
        <p>Page content</p>
      </AppShell>,
    );

    expect(screen.getByRole('banner')).toHaveTextContent('Leave Management');
    const nav = screen.getByRole('navigation', { name: 'Main' });
    expect(within(nav).getByRole('link', { name: 'System health' })).toHaveAttribute('aria-current', 'page');
    expect(within(screen.getByRole('main')).getByText('Page content')).toBeInTheDocument();
    expect(screen.getByRole('contentinfo')).toHaveTextContent('Employee Leave Management System');
  });

  it('offers a skip link that targets the focusable main region', () => {
    render(
      <AppShell>
        <p>Page content</p>
      </AppShell>,
    );

    expect(screen.getByRole('link', { name: 'Skip to main content' })).toHaveAttribute('href', '#main');
    const main = screen.getByRole('main');
    expect(main).toHaveAttribute('id', 'main');
    expect(main).toHaveAttribute('tabindex', '-1');
  });
});
