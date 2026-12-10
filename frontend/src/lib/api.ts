import type {
  Availability,
  Booking,
  CreateBookingPayload,
  ReschedulePayload,
  Service,
} from '../types'

const API_BASE = import.meta.env.VITE_API_BASE ?? ''

export interface ErrorDetail {
  field?: string
  message: string
}

interface ErrorBody {
  error?: {
    code?: string
    message?: string
    details?: ErrorDetail[]
  }
}

export class ApiError extends Error {
  status: number
  code: string
  details: ErrorDetail[]

  constructor(status: number, code: string, message: string, details: ErrorDetail[] = []) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_BASE}${path}`, init)
  } catch {
    throw new ApiError(
      0,
      'network_error',
      'Could not reach the booking service. Please check your connection and try again.',
    )
  }

  let body: unknown = null
  try {
    body = await response.json()
  } catch {
    // A non-JSON response is handled below with the HTTP status.
  }

  if (!response.ok) {
    const errorBody = body as ErrorBody | null
    throw new ApiError(
      response.status,
      errorBody?.error?.code ?? 'request_failed',
      errorBody?.error?.message ?? `The request failed (HTTP ${response.status}).`,
      errorBody?.error?.details ?? [],
    )
  }

  return (body as { data: T }).data
}

function jsonRequest<T>(path: string, method: 'POST' | 'PATCH', payload?: unknown): Promise<T> {
  return request<T>(path, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: payload === undefined ? undefined : JSON.stringify(payload),
  })
}

export function getServices(): Promise<Service[]> {
  return request<Service[]>('/api/services')
}

export function getAvailability(
  date: string,
  serviceId?: number,
  barberId?: number,
): Promise<Availability> {
  const params = new URLSearchParams({ date })
  if (serviceId !== undefined) params.set('service_id', String(serviceId))
  if (barberId !== undefined) params.set('barber_id', String(barberId))
  return request<Availability>(`/api/availability?${params.toString()}`)
}

export function createBooking(payload: CreateBookingPayload): Promise<Booking> {
  return jsonRequest<Booking>('/api/bookings', 'POST', payload)
}

export function getBooking(id: number | string): Promise<Booking> {
  return request<Booking>(`/api/bookings/${id}`)
}

export function rescheduleBooking(id: number, payload: ReschedulePayload): Promise<Booking> {
  return jsonRequest<Booking>(`/api/bookings/${id}`, 'PATCH', payload)
}

export function cancelBooking(id: number): Promise<Booking> {
  return jsonRequest<Booking>(`/api/bookings/${id}/cancel`, 'PATCH')
}

/** Turn any thrown value into one readable sentence for the UI. */
export function describeError(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.details.length > 0) {
      const details = error.details
        .map((detail) => (detail.field ? `${detail.field}: ${detail.message}` : detail.message))
        .join(' ')
      return `${error.message} ${details}`
    }
    return error.message
  }
  if (error instanceof Error) return error.message
  return 'Something went wrong. Please try again.'
}
