import { apiBaseUrl } from '../config';

/** The body GET /api/health returns with both 200 and 503. */
export interface HealthBody {
  status: 'ok' | 'degraded';
  database: 'up' | 'down';
}

export type HealthResult =
  | { state: 'up' | 'down'; httpStatus: number; status: HealthBody['status']; database: HealthBody['database'] }
  | { state: 'unreachable'; reason: string };

export interface FetchHealthOptions {
  baseUrl?: string;
  fetchImpl?: typeof fetch;
  signal?: AbortSignal;
}

function isHealthBody(value: unknown): value is HealthBody {
  if (typeof value !== 'object' || value === null) {
    return false;
  }
  const candidate = value as Record<string, unknown>;
  return (
    (candidate.status === 'ok' || candidate.status === 'degraded') &&
    (candidate.database === 'up' || candidate.database === 'down')
  );
}

function unreachable(reason: string): HealthResult {
  return { state: 'unreachable', reason };
}

/**
 * Calls GET /api/health. 200 with database "up" is "up"; 503 (or a database "down") is "down";
 * anything else, including a network failure, is "unreachable". Rethrows only when aborted.
 */
export async function fetchHealth(options: FetchHealthOptions = {}): Promise<HealthResult> {
  const { baseUrl = apiBaseUrl(), fetchImpl = globalThis.fetch, signal } = options;

  let response: Response;
  try {
    response = await fetchImpl(`${baseUrl}/api/health`, {
      headers: { Accept: 'application/json' },
      signal,
    });
  } catch (error) {
    if (signal?.aborted) {
      throw error;
    }
    return unreachable('The API could not be reached.');
  }

  if (response.status !== 200 && response.status !== 503) {
    return unreachable(`The API answered with HTTP ${response.status}.`);
  }

  let body: unknown;
  try {
    body = await response.json();
  } catch {
    return unreachable('The API answered with a response that is not JSON.');
  }
  if (!isHealthBody(body)) {
    return unreachable('The API answered with an unexpected health response.');
  }

  const up = response.status === 200 && body.database === 'up';
  return { state: up ? 'up' : 'down', httpStatus: response.status, status: body.status, database: body.database };
}
