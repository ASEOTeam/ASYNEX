import axios, { type AxiosError, type InternalAxiosRequestConfig } from 'axios'

import { resolveApiBaseUrl } from '@/lib/env'

import {
  getAccessToken,
  getRefreshToken,
  notifySessionLost,
  setAccessToken,
  setRefreshToken,
} from './tokenStorage'
import type { RefreshResponse } from './types'

export class ApiError extends Error {
  readonly status: number
  readonly fieldErrors: Record<string, string[]>

  constructor(
    message: string,
    status: number,
    fieldErrors: Record<string, string[]> = {},
  ) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.fieldErrors = fieldErrors
  }
}

interface RetryableConfig extends InternalAxiosRequestConfig {
  _retry?: boolean
  _skipAuthRefresh?: boolean
}

export function parseApiError(error: unknown): ApiError {
  if (error instanceof ApiError) return error
  if (!axios.isAxiosError(error)) {
    return new ApiError(
      error instanceof Error ? error.message : 'Unexpected error',
      0,
    )
  }

  const axiosErr = error as AxiosError<Record<string, unknown>>
  const status = axiosErr.response?.status ?? 0
  const data = axiosErr.response?.data

  if (!data || typeof data !== 'object') {
    return new ApiError(
      status === 0
        ? 'Network error. Please check your connection.'
        : axiosErr.message,
      status,
    )
  }

  const fieldErrors: Record<string, string[]> = {}
  for (const [key, val] of Object.entries(data)) {
    if (key === 'detail') continue
    if (Array.isArray(val)) {
      fieldErrors[key] = val.map((item) => String(item))
    } else if (typeof val === 'string') {
      fieldErrors[key] = [val]
    }
  }

  const detail =
    typeof data.detail === 'string'
      ? data.detail
      : Object.values(fieldErrors)[0]?.[0] ?? axiosErr.message

  return new ApiError(detail, status, fieldErrors)
}

export const apiClient = axios.create({
  baseURL: resolveApiBaseUrl(),
  timeout: 25_000,
  headers: {
    Accept: 'application/json',
    'Content-Type': 'application/json',
  },
})

let refreshPromise: Promise<string | null> | null = null

async function performTokenRefresh(): Promise<string | null> {
  const refresh = getRefreshToken()
  if (!refresh) return null

  const remember =
    typeof window !== 'undefined' &&
    window.localStorage.getItem('asynex_web_refresh_token') !== null

  try {
    const response = await axios.post<RefreshResponse>(
      `${resolveApiBaseUrl()}/auth/refresh/`,
      { refresh },
      {
        timeout: 25_000,
        headers: {
          Accept: 'application/json',
          'Content-Type': 'application/json',
        },
      },
    )
    const { access, refresh: rotatedRefresh } = response.data
    setAccessToken(access)
    if (rotatedRefresh) {
      setRefreshToken(rotatedRefresh, remember)
    }
    return access
  } catch {
    return null
  }
}

apiClient.interceptors.request.use((config) => {
  const token = getAccessToken()
  if (token && !config.headers.Authorization) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  async (error: unknown) => {
    if (!axios.isAxiosError(error)) {
      return Promise.reject(parseApiError(error))
    }

    const originalConfig = error.config as RetryableConfig | undefined
    const status = error.response?.status

    if (
      status === 401 &&
      originalConfig &&
      !originalConfig._retry &&
      !originalConfig._skipAuthRefresh &&
      !originalConfig.url?.includes('/auth/login/') &&
      !originalConfig.url?.includes('/auth/refresh/')
    ) {
      originalConfig._retry = true
      if (!refreshPromise) {
        refreshPromise = performTokenRefresh().finally(() => {
          refreshPromise = null
        })
      }

      const nextAccess = await refreshPromise
      if (nextAccess) {
        originalConfig.headers.Authorization = `Bearer ${nextAccess}`
        return apiClient.request(originalConfig)
      }

      notifySessionLost()
    }

    return Promise.reject(parseApiError(error))
  },
)
