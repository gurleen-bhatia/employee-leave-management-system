import type { ReactNode } from 'react';

export interface AppShellProps {
  children: ReactNode;
}

/** Page frame shared by every screen: skip link, banner, main navigation, main content, footer. */
export function AppShell({ children }: AppShellProps) {
  return (
    <div className="app-shell">
      <a className="skip-link" href="#main">
        Skip to main content
      </a>
      <header className="app-header">
        <div className="app-header__inner">
          <span className="app-brand">Leave Management</span>
          <nav className="app-nav" aria-label="Main">
            <ul>
              <li>
                <a href="/" aria-current="page">
                  System health
                </a>
              </li>
            </ul>
          </nav>
        </div>
      </header>
      <main id="main" className="app-main" tabIndex={-1}>
        {children}
      </main>
      <footer className="app-footer">
        <p>Employee Leave Management System</p>
      </footer>
    </div>
  );
}
