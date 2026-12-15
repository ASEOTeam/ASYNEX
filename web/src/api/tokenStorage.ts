const REFRESH_TOKEN_KEY = 'asynex_web_refresh_token'

let inMemoryAccessToken: string | null = null
const sessionLostListeners = new Set<() => void>()

export function getAccessToken(): string | null {
  return inMemoryAccessToken
}

export function setAccessToken(token: string | null): void {
  inMemoryAccessToken = token
}

export function getRefreshToken(): string | null {
  if (typeof window === 'undefined') return null
  return (
    window.localStorage.getItem(REFRESH_TOKEN_KEY) ??
    window.sessionStorage.getItem(REFRESH_TOKEN_KEY)
  )
}

export function setRefreshToken(token: string, remember: boolean): void {
  if (typeof window === 'undefined') return
  window.localStorage.removeItem(REFRESH_TOKEN_KEY)
  window.sessionStorage.removeItem(REFRESH_TOKEN_KEY)
  const storage = remember ? window.localStorage : window.sessionStorage
  storage.setItem(REFRESH_TOKEN_KEY, token)
}

export function clearTokens(): void {
  inMemoryAccessToken = null
  if (typeof window === 'undefined') return
  window.localStorage.removeItem(REFRESH_TOKEN_KEY)
  window.sessionStorage.removeItem(REFRESH_TOKEN_KEY)
}

export function subscribeSessionLost(listener: () => void): () => void {
  sessionLostListeners.add(listener)
  return () => {
    sessionLostListeners.delete(listener)
  }
}

export function notifySessionLost(): void {
  clearTokens()
  for (const listener of sessionLostListeners) {
    listener()
  }
}
