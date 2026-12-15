const DEFAULT_STAGING_API_URL =
  'https://asynex-backend-staging.onrender.com/api/v1'

/**
 * Normalizes and validates `VITE_API_BASE_URL` (strips trailing slashes).
 * Falls back to `/api/v1` (Vite proxy) in local dev when explicitly set,
 * or the Render staging URL by default.
 */
export function resolveApiBaseUrl(raw?: string): string {
  const candidate = (raw ?? import.meta.env.VITE_API_BASE_URL ?? '').trim()
  const value = candidate || DEFAULT_STAGING_API_URL
  const withoutTrailing = value.replace(/\/+$/, '')

  if (withoutTrailing.startsWith('/')) {
    return withoutTrailing
  }

  let parsed: URL
  try {
    parsed = new URL(withoutTrailing)
  } catch {
    throw new Error(`Invalid VITE_API_BASE_URL: "${value}"`)
  }

  if (parsed.protocol !== 'http:' && parsed.protocol !== 'https:') {
    throw new Error(`VITE_API_BASE_URL must use http or https: "${value}"`)
  }

  return withoutTrailing
}
