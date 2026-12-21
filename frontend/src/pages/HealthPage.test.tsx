import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';

import type { HealthResult } from '../api/health';
import { HealthPage } from './HealthPage';

const UP: HealthResult = { state: 'up', httpStatus: 200, status: 'ok', database: 'up' };
const DOWN: HealthResult = { state: 'down', httpStatus: 503, status: 'degraded', database: 'down' };

function deferred() {
  let resolve: (value: HealthResult) => void = () => undefined;
  const promise = new Promise<HealthResult>((res) => {
    resolve = res;
  });
  return { promise, resolve };
}

describe('HealthPage', () => {
  it('shows a busy status while checking, then the up state', async () => {
    const pending = deferred();
    render(<HealthPage loadHealth={() => pending.promise} />);

    expect(screen.getByRole('heading', { level: 1, name: 'System health' })).toBeInTheDocument();
    const status = screen.getByRole('status');
    expect(status).toHaveAttribute('aria-busy', 'true');
    expect(status).toHaveTextContent('Checking…');

    pending.resolve(UP);

    await waitFor(() => expect(status).toHaveTextContent('All systems up'));
    expect(status).toHaveAttribute('aria-busy', 'false');
    expect(status).toHaveTextContent(/Database\s*up/);
    expect(status).toHaveTextContent(/HTTP status\s*200/);
    expect(status).toHaveClass('health-status--up');
  });

  it('shows the database down state for a 503', async () => {
    render(<HealthPage loadHealth={() => Promise.resolve(DOWN)} />);

    const status = screen.getByRole('status');
    await waitFor(() => expect(status).toHaveTextContent('Database down'));
    expect(status).toHaveTextContent(/Overall status\s*degraded/);
    expect(status).toHaveTextContent(/Database\s*down/);
    expect(status).toHaveTextContent(/HTTP status\s*503/);
    expect(status).toHaveClass('health-status--down');
  });

  it('shows the reason when the API is unreachable', async () => {
    const unreachable: HealthResult = { state: 'unreachable', reason: 'The API could not be reached.' };
    render(<HealthPage loadHealth={() => Promise.resolve(unreachable)} />);

    const status = screen.getByRole('status');
    await waitFor(() => expect(status).toHaveTextContent('API unreachable'));
    expect(status).toHaveTextContent('The API could not be reached.');
  });

  it('shows an unexpected failure when loading rejects', async () => {
    render(<HealthPage loadHealth={() => Promise.reject(new Error('boom'))} />);

    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('The health check failed unexpectedly.'));
  });

  it('checks again when the button is pressed', async () => {
    const user = userEvent.setup();
    const loadHealth = vi
      .fn<(signal: AbortSignal) => Promise<HealthResult>>()
      .mockResolvedValueOnce(DOWN)
      .mockResolvedValueOnce(UP);
    render(<HealthPage loadHealth={loadHealth} />);
    const status = screen.getByRole('status');
    await waitFor(() => expect(status).toHaveTextContent('Database down'));

    await user.click(screen.getByRole('button', { name: 'Check again' }));

    await waitFor(() => expect(status).toHaveTextContent('All systems up'));
    expect(loadHealth).toHaveBeenCalledTimes(2);
  });

  it('aborts the check and ignores its result after unmounting', async () => {
    const pending = deferred();
    let received: AbortSignal | undefined;
    const { unmount } = render(
      <HealthPage
        loadHealth={(signal) => {
          received = signal;
          return pending.promise;
        }}
      />,
    );

    unmount();
    pending.resolve(UP);
    await pending.promise;

    expect(received?.aborted).toBe(true);
  });

  it('ignores a rejection that arrives after unmounting', async () => {
    let reject: (reason: unknown) => void = () => undefined;
    const pending = new Promise<HealthResult>((_, rej) => {
      reject = rej;
    });
    const { unmount } = render(<HealthPage loadHealth={() => pending} />);

    unmount();
    reject(new Error('late'));

    await expect(pending).rejects.toThrow('late');
  });

  it('calls GET /api/health by default', async () => {
    const fetchMock = vi.fn<typeof fetch>(() =>
      Promise.resolve({ status: 200, json: () => Promise.resolve({ status: 'ok', database: 'up' }) } as unknown as Response),
    );
    vi.stubGlobal('fetch', fetchMock);
    vi.stubEnv('VITE_API_BASE_URL', 'http://backend.test');

    render(<HealthPage />);

    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('All systems up'));
    expect(fetchMock).toHaveBeenCalledWith('http://backend.test/api/health', expect.anything());
  });
});
