import { useEffect, useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import { createBooking, describeError, getAvailability } from '../lib/api'
import {
  defaultBookingDate,
  formatDate,
  formatMoney,
  initials,
  maxBookingDate,
  todayISO,
} from '../lib/date'
import type { Availability, Booking, Service } from '../types'
import {
  AlertCircle,
  ArrowRight,
  Calendar,
  Check,
  Clock,
  Phone,
  Scissors,
  ShieldCheck,
  Sparkle,
  User,
} from './Icons'

interface BookingWizardProps {
  services: Service[]
  servicesLoading: boolean
  servicesError: string | null
  selectedServiceId: number | null
  onSelectService: (serviceId: number) => void
  onManage: (bookingId: number) => void
}

export function BookingWizard({
  services,
  servicesLoading,
  servicesError,
  selectedServiceId,
  onSelectService,
  onManage,
}: BookingWizardProps) {
  const [date, setDate] = useState(defaultBookingDate)
  const [availability, setAvailability] = useState<Availability | null>(null)
  const [availabilityLoading, setAvailabilityLoading] = useState(false)
  const [availabilityError, setAvailabilityError] = useState<string | null>(null)
  const [reloadKey, setReloadKey] = useState(0)
  const [barberId, setBarberId] = useState<number | null>(null)
  const [time, setTime] = useState<string | null>(null)
  const [name, setName] = useState('')
  const [phone, setPhone] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [formError, setFormError] = useState<string | null>(null)
  const [booking, setBooking] = useState<Booking | null>(null)

  const selectedService = services.find((service) => service.id === selectedServiceId) ?? null

  useEffect(() => {
    if (selectedServiceId === null) {
      setAvailability(null)
      setAvailabilityError(null)
      setAvailabilityLoading(false)
      return
    }

    let active = true
    setAvailabilityLoading(true)
    setAvailabilityError(null)
    setTime(null)

    getAvailability(date, selectedServiceId)
      .then((result) => {
        if (!active) return
        setAvailability(result)
        setBarberId((current) => {
          const stillThere =
            current !== null &&
            result.availability.some((entry) => entry.barber_id === current)
          return stillThere ? current : null
        })
      })
      .catch((error) => {
        if (!active) return
        setAvailability(null)
        setAvailabilityError(describeError(error))
      })
      .finally(() => {
        if (active) setAvailabilityLoading(false)
      })

    return () => {
      active = false
    }
  }, [date, selectedServiceId, reloadKey])

  const barbers = useMemo(() => {
    const unique = new Map<number, { id: number; name: string; slots: string[] }>()
    availability?.availability.forEach((entry) => {
      const existing = unique.get(entry.barber_id)
      if (existing) {
        existing.slots = [...new Set([...existing.slots, ...entry.available_start_times])]
      } else {
        unique.set(entry.barber_id, {
          id: entry.barber_id,
          name: entry.barber_name,
          slots: [...entry.available_start_times],
        })
      }
    })
    return Array.from(unique.values())
  }, [availability])

  const selectedBarber = barbers.find((barber) => barber.id === barberId) ?? null
  const slots = selectedBarber?.slots ?? []

  const hasContact = name.trim().length >= 2 && phone.trim().length > 0
  const canSubmit =
    Boolean(selectedService) && barberId !== null && time !== null && hasContact

  function chooseService(serviceId: number) {
    onSelectService(serviceId)
    setBarberId(null)
    setTime(null)
    setFormError(null)
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!selectedService || barberId === null || !time) {
      setFormError('Choose a service, barber and time before confirming.')
      return
    }

    setSubmitting(true)
    setFormError(null)

    try {
      const created = await createBooking({
        customer_name: name.trim(),
        customer_phone: phone.trim(),
        service_id: selectedService.id,
        barber_id: barberId,
        booking_date: date,
        start_time: time,
      })
      setBooking(created)
      setReloadKey((value) => value + 1)
    } catch (error) {
      setFormError(describeError(error))
    } finally {
      setSubmitting(false)
    }
  }

  function bookAnother() {
    setBooking(null)
    setBarberId(null)
    setTime(null)
    setName('')
    setPhone('')
    setFormError(null)
    setDate(defaultBookingDate())
  }

  return (
    <section className="section booking-section" id="book">
      <div className="container booking-layout">
        <div className="booking-copy">
          <p className="eyebrow">
            <span className="eyebrow-dot" />
            Book in under a minute
          </p>
          <h2>
            Your chair
            <br />
            is waiting.
          </h2>
          <p>
            Four quick choices and you are in. Everything is checked against the live diary,
            so nobody ends up in the same chair at the same time.
          </p>

          <ul className="booking-perks">
            <li>
              <span>
                <Calendar />
              </span>
              <div>
                <strong>Live availability</strong>
                <small>Only real, open times are shown.</small>
              </div>
            </li>
            <li>
              <span>
                <ShieldCheck />
              </span>
              <div>
                <strong>No double bookings</strong>
                <small>Every slot is locked and checked on save.</small>
              </div>
            </li>
            <li>
              <span>
                <Sparkle />
              </span>
              <div>
                <strong>Easy changes</strong>
                <small>Reschedule or cancel with your booking ID.</small>
              </div>
            </li>
          </ul>

          <div className="booking-side-note">
            <Clock />
            <span>
              Open Monday to Saturday, <strong>08:00–17:00</strong>. Sundays are for resting.
            </span>
          </div>
        </div>

        {booking ? (
          <div className="booking-card card success-card" aria-live="polite">
            <span className="success-icon">
              <Check />
            </span>
            <p className="eyebrow eyebrow-centered">Booking confirmed</p>
            <h3>You&apos;re booked in.</h3>
            <p className="success-lede">
              Keep booking <strong>#{booking.id}</strong> safe — you will need it to reschedule
              or cancel.
            </p>

            <div className="success-details">
              <div>
                <span>Service</span>
                <strong>{booking.service_name}</strong>
              </div>
              <div>
                <span>Barber</span>
                <strong>{booking.barber_name}</strong>
              </div>
              <div>
                <span>When</span>
                <strong>
                  {formatDate(booking.booking_date)} · {booking.start_time}
                </strong>
              </div>
              <div>
                <span>Total</span>
                <strong>{formatMoney(booking.price)}</strong>
              </div>
            </div>

            <div className="success-actions">
              <button type="button" className="btn btn-primary" onClick={() => onManage(booking.id)}>
                Manage booking
                <ArrowRight />
              </button>
              <button type="button" className="btn btn-ghost" onClick={bookAnother}>
                Book another
              </button>
            </div>
          </div>
        ) : (
          <form className="booking-card card" onSubmit={handleSubmit} noValidate>
            <div className="booking-card-head">
              <div>
                <span className="booking-card-kicker">Appointment builder</span>
                <h3>Let&apos;s get you in.</h3>
              </div>
              <span className="booking-card-badge">
                <Scissors />
              </span>
            </div>

            <div className="step">
              <div className="step-head">
                <span className="step-number">1</span>
                <div>
                  <h4>Choose your service</h4>
                  <p>Pick the finish you are after.</p>
                </div>
              </div>

              {servicesError && (
                <div className="alert alert-error" role="alert">
                  <AlertCircle />
                  <span>{servicesError}</span>
                </div>
              )}

              <div className="service-options">
                {servicesLoading &&
                  Array.from({ length: 4 }, (_, index) => (
                    <span className="service-option service-option-skeleton" key={index} />
                  ))}

                {!servicesLoading &&
                  services.map((service) => {
                    const selected = service.id === selectedServiceId
                    return (
                      <button
                        type="button"
                        key={service.id}
                        className={`service-option ${selected ? 'is-selected' : ''}`}
                        aria-pressed={selected}
                        onClick={() => chooseService(service.id)}
                      >
                        <span className="service-option-name">{service.name}</span>
                        <span className="service-option-meta">
                          {service.duration_minutes} min · {formatMoney(service.price)}
                        </span>
                        <span className="service-option-check">
                          <Check />
                        </span>
                      </button>
                    )
                  })}
              </div>
            </div>

            <div className={`step ${selectedServiceId === null ? 'is-muted' : ''}`}>
              <div className="step-head">
                <span className="step-number">2</span>
                <div>
                  <h4>Pick a date &amp; barber</h4>
                  <p>We will show only chairs that are free.</p>
                </div>
              </div>

              <div className="field">
                <label htmlFor="booking-date">Date</label>
                <div className="input-wrap">
                  <Calendar />
                  <input
                    id="booking-date"
                    type="date"
                    value={date}
                    min={todayISO()}
                    max={maxBookingDate()}
                    onChange={(event) => {
                      setDate(event.target.value)
                      setBarberId(null)
                      setTime(null)
                    }}
                    required
                  />
                </div>
              </div>

              {availabilityLoading && (
                <div className="inline-loader">
                  <span className="spinner" />
                  Checking the diary…
                </div>
              )}

              {availabilityError && (
                <div className="alert alert-error" role="alert">
                  <AlertCircle />
                  <span>{availabilityError}</span>
                  <button
                    type="button"
                    className="alert-action"
                    onClick={() => setReloadKey((value) => value + 1)}
                  >
                    Retry
                  </button>
                </div>
              )}

              {!availabilityLoading && availability && !availability.is_open && (
                <div className="alert alert-info" role="status">
                  <Clock />
                  <span>We are closed on Sundays. Choose another day to see open times.</span>
                </div>
              )}

              {!availabilityLoading &&
                availability?.is_open &&
                barbers.length === 0 &&
                !availabilityError && (
                  <p className="hint">No active barbers are available for this service.</p>
                )}

              {!availabilityLoading && barbers.length > 0 && (
                <div className="barber-grid">
                  {barbers.map((barber) => {
                    const selected = barber.id === barberId
                    return (
                      <button
                        type="button"
                        key={barber.id}
                        className={`barber-option ${selected ? 'is-selected' : ''}`}
                        aria-pressed={selected}
                        onClick={() => {
                          setBarberId(barber.id)
                          setTime(null)
                        }}
                      >
                        <span className="barber-avatar">{initials(barber.name)}</span>
                        <span className="barber-copy">
                          <strong>{barber.name}</strong>
                          <small>
                            {barber.slots.length > 0
                              ? `${barber.slots.length} times open`
                              : 'Fully booked'}
                          </small>
                        </span>
                        <span className="barber-check">
                          <Check />
                        </span>
                      </button>
                    )
                  })}
                </div>
              )}
            </div>

            <div className={`step ${barberId === null ? 'is-muted' : ''}`}>
              <div className="step-head">
                <span className="step-number">3</span>
                <div>
                  <h4>Choose a time</h4>
                  <p>All times are Johannesburg local time.</p>
                </div>
              </div>

              {barberId === null && <p className="hint">Pick a barber to see open times.</p>}

              {barberId !== null && slots.length === 0 && (
                <div className="alert alert-info" role="status">
                  <Clock />
                  <span>This barber is full on this day. Try another barber or date.</span>
                </div>
              )}

              {barberId !== null && slots.length > 0 && (
                <div className="time-grid">
                  {slots.map((slot) => {
                    const selected = slot === time
                    return (
                      <button
                        type="button"
                        key={slot}
                        className={`time-chip ${selected ? 'is-selected' : ''}`}
                        aria-pressed={selected}
                        onClick={() => setTime(slot)}
                      >
                        {slot}
                      </button>
                    )
                  })}
                </div>
              )}
            </div>

            <div className={`step ${time === null ? 'is-muted' : ''}`}>
              <div className="step-head">
                <span className="step-number">4</span>
                <div>
                  <h4>Your details</h4>
                  <p>So we know whose chair to keep warm.</p>
                </div>
              </div>

              <div className="field-row">
                <div className="field">
                  <label htmlFor="customer-name">Full name</label>
                  <div className="input-wrap">
                    <User />
                    <input
                      id="customer-name"
                      type="text"
                      value={name}
                      placeholder="Sibusiso Khumalo"
                      autoComplete="name"
                      maxLength={100}
                      onChange={(event) => setName(event.target.value)}
                      required
                    />
                  </div>
                </div>

                <div className="field">
                  <label htmlFor="customer-phone">Phone number</label>
                  <div className="input-wrap">
                    <Phone />
                    <input
                      id="customer-phone"
                      type="tel"
                      value={phone}
                      placeholder="082 123 4567"
                      autoComplete="tel"
                      maxLength={20}
                      onChange={(event) => setPhone(event.target.value)}
                      required
                    />
                  </div>
                </div>
              </div>
              <p className="field-hint">Use 9 to 15 digits. Spaces, dashes and + are fine.</p>
            </div>

            {formError && (
              <div className="alert alert-error" role="alert">
                <AlertCircle />
                <span>{formError}</span>
              </div>
            )}

            {selectedService && time && selectedBarber && (
              <div className="booking-summary">
                <div>
                  <span>Service</span>
                  <strong>{selectedService.name}</strong>
                </div>
                <div>
                  <span>Barber</span>
                  <strong>{selectedBarber.name}</strong>
                </div>
                <div>
                  <span>When</span>
                  <strong>
                    {formatDate(date)} · {time}
                  </strong>
                </div>
                <div className="summary-total">
                  <span>Total</span>
                  <strong>{formatMoney(selectedService.price)}</strong>
                </div>
              </div>
            )}

            <button type="submit" className="btn btn-primary btn-wide" disabled={!canSubmit || submitting}>
              {submitting ? (
                <>
                  <span className="spinner spinner-light" />
                  Confirming…
                </>
              ) : (
                <>
                  Confirm booking
                  <ArrowRight />
                </>
              )}
            </button>
            <p className="form-footnote">
              No payment needed now. Your slot is held as soon as you confirm.
            </p>
          </form>
        )}
      </div>
    </section>
  )
}
