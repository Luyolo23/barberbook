export interface Service {
  id: number
  name: string
  duration_minutes: number
  price: number
}

export interface AvailabilityEntry {
  barber_id: number
  barber_name: string
  service_id: number
  service_name: string
  duration_minutes: number
  available_start_times: string[]
}

export interface Availability {
  date: string
  is_open: boolean
  availability: AvailabilityEntry[]
}

export type BookingStatus = 'CONFIRMED' | 'CANCELLED'

export interface Booking {
  id: number
  customer_name: string
  customer_phone: string
  service_id: number
  service_name: string
  price: number
  barber_id: number
  barber_name: string
  booking_date: string
  start_time: string
  end_time: string
  status: BookingStatus
  created_at: string
  updated_at: string
}

export interface CreateBookingPayload {
  customer_name: string
  customer_phone: string
  service_id: number
  barber_id: number
  booking_date: string
  start_time: string
}

export interface ReschedulePayload {
  booking_date?: string
  start_time?: string
}
