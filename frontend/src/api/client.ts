import type { FieldErrors } from './types'

export class ApiError extends Error {
  readonly status: number
  readonly code: string
  readonly fields: FieldErrors
  readonly retryAfter: number | null

  constructor(
    status: number,
    code: string,
    message: string,
    fields: FieldErrors = {},
    retryAfter: number | null = null,
  ) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.fields = fields
    this.retryAfter = retryAfter
  }
}

interface RequestOptions {
  method?: 'GET' | 'POST' | 'PATCH' | 'PUT' | 'DELETE'
  body?: unknown
  token?: string | null
  responseType?: 'json' | 'blob'
}

const UNAVAILABLE_STATUSES = new Set([502, 503, 504])

function unavailable(status: number): ApiError {
  return new ApiError(status, 'server_unavailable', 'Server nije dostupan. Pokušaj ponovo.')
}

let unauthorizedHandler: (() => void) | null = null

export function onUnauthorized(handler: (() => void) | null): void {
  unauthorizedHandler = handler
}

export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (options.body !== undefined && !(options.body instanceof FormData)) headers['Content-Type'] = 'application/json'
  if (options.token) headers.Authorization = `Bearer ${options.token}`

  let response: Response
  try {
    response = await fetch(`/api${path}`, {
      method: options.method ?? 'GET',
      headers,
      body: options.body instanceof FormData 
            ? options.body
            : options.body === undefined ? undefined : JSON.stringify(options.body),

    })
  } catch {
    throw unavailable(0)
  }

  if (UNAVAILABLE_STATUSES.has(response.status)) throw unavailable(response.status)

  if (response.status === 204) return undefined as T
  if (response.ok && options.responseType === 'blob'){
    return (await response.blob()) as T
  }

  const data: unknown = await response.json().catch(() => null)

  if (response.ok) return data as T

  const error = (data as { error?: { code?: string; message?: string; fields?: FieldErrors } } | null)
    ?.error
  const retryAfter = Number(response.headers.get('Retry-After')) || null
  const apiError = new ApiError(
    response.status,
    error?.code ?? 'unknown_error',
    error?.message ?? 'Došlo je do greške. Pokušaj ponovo.',
    error?.fields ?? {},
    retryAfter,
  )

  if (response.status === 401 && options.token) unauthorizedHandler?.()

  throw apiError
}
