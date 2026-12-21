/** Trims whitespace and trailing slashes, so paths can be appended with a leading slash. */
export function normaliseBaseUrl(value: string | undefined): string {
  return (value ?? '').trim().replace(/\/+$/, '');
}

/** The backend origin from VITE_API_BASE_URL (baked in at build time); empty means same origin. */
export function apiBaseUrl(): string {
  return normaliseBaseUrl(import.meta.env.VITE_API_BASE_URL);
}
