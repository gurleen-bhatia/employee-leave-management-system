import { describe, expect, it, vi } from 'vitest';

import { apiBaseUrl, normaliseBaseUrl } from './config';

describe('normaliseBaseUrl', () => {
  it('returns an empty string when unset', () => {
    expect(normaliseBaseUrl(undefined)).toBe('');
  });

  it('trims whitespace and trailing slashes', () => {
    expect(normaliseBaseUrl('  http://localhost:8000//  ')).toBe('http://localhost:8000');
  });

  it('leaves a clean origin unchanged', () => {
    expect(normaliseBaseUrl('https://api.example.test')).toBe('https://api.example.test');
  });
});

describe('apiBaseUrl', () => {
  it('reads VITE_API_BASE_URL', () => {
    vi.stubEnv('VITE_API_BASE_URL', 'http://backend.test:8000/');
    expect(apiBaseUrl()).toBe('http://backend.test:8000');
  });
});
