import { describe, expect, it, vi } from 'vitest';

import { fetchHealth } from './health';

function fakeResponse(status: number, body: unknown): Response {
  return { status, json: () => Promise.resolve(body) } as unknown as Response;
}

function fakeFetch(response: Response) {
  return vi.fn<typeof fetch>(() => Promise.resolve(response));
}

describe('fetchHealth', () => {
  it('reports up for 200 with the database up', async () => {
    const fetchImpl = fakeFetch(fakeResponse(200, { status: 'ok', database: 'up' }));

    const result = await fetchHealth({ baseUrl: 'http://api.test', fetchImpl });

    expect(result).toEqual({ state: 'up', httpStatus: 200, status: 'ok', database: 'up' });
    expect(fetchImpl).toHaveBeenCalledWith(
      'http://api.test/api/health',
      expect.objectContaining({ headers: { Accept: 'application/json' } }),
    );
  });

  it('reports down for 503 with the database down', async () => {
    const fetchImpl = fakeFetch(fakeResponse(503, { status: 'degraded', database: 'down' }));

    const result = await fetchHealth({ baseUrl: '', fetchImpl });

    expect(result).toEqual({ state: 'down', httpStatus: 503, status: 'degraded', database: 'down' });
    expect(fetchImpl).toHaveBeenCalledWith('/api/health', expect.anything());
  });

  it('reports unreachable when the request fails', async () => {
    const fetchImpl = vi.fn<typeof fetch>(() => Promise.reject(new TypeError('Failed to fetch')));

    const result = await fetchHealth({ baseUrl: '', fetchImpl });

    expect(result).toEqual({ state: 'unreachable', reason: 'The API could not be reached.' });
  });

  it('rethrows when the request was aborted', async () => {
    const controller = new AbortController();
    controller.abort();
    const fetchImpl = vi.fn<typeof fetch>(() => Promise.reject(new Error('aborted')));

    await expect(fetchHealth({ baseUrl: '', fetchImpl, signal: controller.signal })).rejects.toThrow('aborted');
  });

  it('reports unreachable for a status other than 200 or 503', async () => {
    const fetchImpl = fakeFetch(fakeResponse(500, {}));

    const result = await fetchHealth({ baseUrl: '', fetchImpl });

    expect(result).toEqual({ state: 'unreachable', reason: 'The API answered with HTTP 500.' });
  });

  it('reports unreachable when the body is not JSON', async () => {
    const response = { status: 200, json: () => Promise.reject(new SyntaxError('bad json')) } as unknown as Response;

    const result = await fetchHealth({ baseUrl: '', fetchImpl: fakeFetch(response) });

    expect(result).toEqual({ state: 'unreachable', reason: 'The API answered with a response that is not JSON.' });
  });

  it.each([null, 'ok', { status: 'ok' }, { status: 'fine', database: 'up' }, { status: 'ok', database: 'maybe' }])(
    'reports unreachable for an unexpected body %j',
    async (body) => {
      const result = await fetchHealth({ baseUrl: '', fetchImpl: fakeFetch(fakeResponse(200, body)) });

      expect(result).toEqual({ state: 'unreachable', reason: 'The API answered with an unexpected health response.' });
    },
  );

  it('reports down for 200 when the database is down', async () => {
    const fetchImpl = fakeFetch(fakeResponse(200, { status: 'degraded', database: 'down' }));

    const result = await fetchHealth({ baseUrl: '', fetchImpl });

    expect(result).toMatchObject({ state: 'down', httpStatus: 200 });
  });

  it('defaults to the global fetch and VITE_API_BASE_URL', async () => {
    vi.stubEnv('VITE_API_BASE_URL', 'http://configured.test/');
    const fetchImpl = fakeFetch(fakeResponse(200, { status: 'ok', database: 'up' }));
    vi.stubGlobal('fetch', fetchImpl);

    const result = await fetchHealth();

    expect(result.state).toBe('up');
    expect(fetchImpl).toHaveBeenCalledWith('http://configured.test/api/health', expect.anything());
  });
});
