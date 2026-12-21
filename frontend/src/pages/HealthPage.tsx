import { useEffect, useState } from 'react';

import { fetchHealth, type HealthResult } from '../api/health';

export interface HealthPageProps {
  /** Loads the health result; defaults to GET /api/health. */
  loadHealth?: (signal: AbortSignal) => Promise<HealthResult>;
}

const defaultLoadHealth = (signal: AbortSignal): Promise<HealthResult> => fetchHealth({ signal });

const UNEXPECTED_FAILURE: HealthResult = {
  state: 'unreachable',
  reason: 'The health check failed unexpectedly.',
};

function HealthDetails({ result }: { result: HealthResult }) {
  if (result.state === 'unreachable') {
    return (
      <>
        <p className="health-status__summary">API unreachable</p>
        <p>{result.reason}</p>
      </>
    );
  }
  return (
    <>
      <p className="health-status__summary">{result.state === 'up' ? 'All systems up' : 'Database down'}</p>
      <dl className="health-status__details">
        <div>
          <dt>Overall status</dt>
          <dd>{result.status}</dd>
        </div>
        <div>
          <dt>Database</dt>
          <dd>{result.database}</dd>
        </div>
        <div>
          <dt>HTTP status</dt>
          <dd>{result.httpStatus}</dd>
        </div>
      </dl>
    </>
  );
}

/** Shows whether the API and its database are reachable, from GET /api/health. */
export function HealthPage({ loadHealth = defaultLoadHealth }: HealthPageProps) {
  const [result, setResult] = useState<HealthResult | null>(null);
  const [checkCount, setCheckCount] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    setResult(null);
    loadHealth(controller.signal).then(
      (next) => {
        if (!controller.signal.aborted) {
          setResult(next);
        }
      },
      () => {
        if (!controller.signal.aborted) {
          setResult(UNEXPECTED_FAILURE);
        }
      },
    );
    return () => {
      controller.abort();
    };
  }, [loadHealth, checkCount]);

  const modifier = result === null ? 'checking' : result.state;

  return (
    <section aria-labelledby="health-heading">
      <h1 id="health-heading">System health</h1>
      <p className="page-intro">Whether the API and its database can be reached.</p>
      <div role="status" aria-busy={result === null} className={`health-status health-status--${modifier}`}>
        {result === null ? <p className="health-status__summary">Checking…</p> : <HealthDetails result={result} />}
      </div>
      <button type="button" className="button" onClick={() => setCheckCount((count) => count + 1)}>
        Check again
      </button>
    </section>
  );
}
