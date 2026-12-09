import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import {
  cancelBooking,
  describeError,
  getAvailability,
  getBooking,
  rescheduleBooking,
} from '../lib/api'
import {
  formatDate,
  formatDateTimeStamp,
  formatMoney,
  maxBookingDate,
  todayISO,
} from '../lib/date'
import type { Booking } from '../types'
import { AlertCircle, Calendar, Check, Clock, Refresh, Search, ShieldCheck } from './Icons'

interface ManageBookingProps {
  requestedId: number | null
}

function Detail({ label, value }: { label: string; value: string }) {
  return (
    <div className="manage-detail">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  )
}

export function ManageBooking({ requestedId }: ManageBookingProps) {
  const [idInput, setIdInput] = useState('')
  const [booking, setBooking] = useState<Booking | null>(null)
  const [lookupError, setLookupError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const [rescheduleDate, setRescheduleDate] = useState('')
  const [times, setTimes] = useState<string[]>([])
  const [timesLoading, setTimesLoading] = useState(false)
  const [timesError, setTimesError] = useState<string | null>(null)
  const [newTime, setNewTime] = useState<string | null>(null)
  const [updating, setUpdating] = useState(false)
  const [cancelling, setCancelling] = useState(false)
  const [actionError, setActionError] = useState<string | null>(null)
  const [actionMessage, setActionMessage] = useState<string | null>(null)

  async function loadBooking(rawId: number | string) {
    const id = Number(rawId)
    if (!Number.isInteger(id) || id < 1) {
      setLookupError('Enter a valid booking ID (a positive number).')
      return
    }

    setLoading(true)
    setLookupError(null)
    setActionError(null)
    setActionMessage(null)

    try {
      const found = await getBooking(id)
      setBooking(found)
      setRescheduleDate(found.booking_date)
      setNewTime(null)
    } catch (error) {
      setBooking(null)
      setLookupError(describeError(error))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (requestedId !== null) {
      setIdInput(String(requestedId))
      void loadBooking(requestedId)
    }
    // Only react to a newly requested booking ID from the success card.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [requestedId])

  useEffect(() => {
    if (!booking || booking.status !== 'CONFIRMED' || !rescheduleDate) {
      setTimes([])
      return
    }

    let active = true
    setTimesLoading(true)
    setTimesError(null)

    getAvailability(rescheduleDate, booking.service_id, booking.barber_id)
      .then((result) => {
        if (!active) return
        const openTimes = result.is_open
          ? (result.availability[0]?.available_start_times ?? [])
          : []
        setTimes(openTimes)
        setNewTime((current) =>
          current !== null && openTimes.includes(current) ? current : null,
        )
      })
      .catch((error) => {
        if (!active) return
        setTimes([])
        setTimesError(describeError(error))
      })
      .finally(() => {
        if (active) setTimesLoading(false)
      })

    return () => {
      active = false
    }
  }, [booking, rescheduleDate])

  async function handleLookup(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    await loadBooking(idInput)
  }

  async function handleReschedule(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!booking || !newTime) return

    setUpdating(true)
    setActionError(null)
    setActionMessage(null)

    try {
      const updated = await rescheduleBooking(booking.id, {
        booking_date: rescheduleDate,
        start_time: newTime,
      })
      setBooking(updated)
      setNewTime(null)
      setActionMessage(
        `Booking #${updated.id} moved to ${formatDate(updated.booking_date)} at ${updated.start_time}.`,
      )
    } catch (error) {
      setActionError(describeError(error))
    } finally {
      setUpdating(false)
    }
  }

  async function handleCancel() {
    if (!booking) return
    const confirmed = window.confirm(
      `Cancel booking #${booking.id} for ${formatDate(booking.booking_date)} at ${booking.start_time}?`,
    )
    if (!confirmed) return

    setCancelling(true)
    setActionError(null)
    setActionMessage(null)

    try {
      const updated = await cancelBooking(booking.id)
      setBooking(updated)
      setActionMessage(`Booking #${updated.id} cancelled. The slot is open again.`)
    } catch (error) {
      setActionError(describeError(error))
    } finally {
      setCancelling(false)
    }
  }

  return (
    <section className="section manage-section" id="manage">
      <div className="container manage-layout">
        <div className="manage-copy">
          <p className="eyebrow eyebrow-light">
            <span className="eyebrow-dot" />
            Already booked?
          </p>
          <h2>
            Need to move
            <br />
            things around?
          </h2>
          <p>
            Drop in your booking ID to view the details, move your appointment, or free up
            the chair if plans changed.
          </p>
          <div className="manage-tip">
            <ShieldCheck />
            <span>
              Your booking ID was shown when you confirmed. Treat it like a key to this
              appointment.
            </span>
          </div>
        </div>

        <div className="manage-card card">
          <form className="lookup-form" onSubmit={handleLookup}>
            <div className="field lookup-field">
              <label htmlFor="booking-id">Booking ID</label>
              <div className="input-wrap">
                <Search />
                <input
                  id="booking-id"
                  type="text"
                  inputMode="numeric"
                  pattern="[0-9]*"
                  placeholder="e.g. 12"
                  value={idInput}
                  onChange={(event) => setIdInput(event.target.value)}
                  required
                />
              </div>
            </div>
            <button type="submit" className="btn btn-primary lookup-button" disabled={loading}>
              {loading ? (
                <>
                  <span className="spinner spinner-light" />
                  Finding…
                </>
              ) : (
                <>
                  Find booking
                  <Search />
                </>
              )}
            </button>
          </form>

          {lookupError && (
            <div className="alert alert-error" role="alert">
              <AlertCircle />
              <span>{lookupError}</span>
            </div>
          )}

          {booking && (
            <div className="manage-booking" aria-live="polite">
              <div className="manage-booking-head">
                <div>
                  <span className="manage-booking-kicker">Appointment</span>
                  <h3>Booking #{booking.id}</h3>
                </div>
                <span className={`status-pill status-${booking.status.toLowerCase()}`}>
                  {booking.status === 'CONFIRMED' ? 'Confirmed' : 'Cancelled'}
                </span>
              </div>

              <div className="manage-details">
                <Detail label="Service" value={booking.service_name} />
                <Detail label="Barber" value={booking.barber_name} />
                <Detail label="Date" value={formatDate(booking.booking_date, true)} />
                <Detail label="Time" value={`${booking.start_time} – ${booking.end_time}`} />
                <Detail label="Name" value={booking.customer_name} />
                <Detail label="Phone" value={booking.customer_phone} />
                <Detail label="Total" value={formatMoney(booking.price)} />
                <Detail label="Booked" value={formatDateTimeStamp(booking.created_at)} />
              </div>

              {actionMessage && (
                <div className="alert alert-success" role="status">
                  <Check />
                  <span>{actionMessage}</span>
                </div>
              )}

              {actionError && (
                <div className="alert alert-error" role="alert">
                  <AlertCircle />
                  <span>{actionError}</span>
                </div>
              )}

              {booking.status === 'CONFIRMED' ? (
                <div className="reschedule-panel">
                  <div className="reschedule-head">
                    <Clock />
                    <div>
                      <h4>Move this booking</h4>
                      <p>Pick a new date and an open time.</p>
                    </div>
                  </div>

                  <form onSubmit={handleReschedule}>
                    <div className="field">
                      <label htmlFor="reschedule-date">New date</label>
                      <div className="input-wrap">
                        <Calendar />
                        <input
                          id="reschedule-date"
                          type="date"
                          value={rescheduleDate}
                          min={todayISO()}
                          max={maxBookingDate()}
                          onChange={(event) => {
                            setRescheduleDate(event.target.value)
                            setNewTime(null)
                            setActionError(null)
                            setActionMessage(null)
                          }}
                          required
                        />
                      </div>
                    </div>

                    {timesLoading && (
                      <div className="inline-loader">
                        <span className="spinner" />
                        Checking open times…
                      </div>
                    )}

                    {timesError && (
                      <div className="alert alert-error" role="alert">
                        <AlertCircle />
                        <span>{timesError}</span>
                      </div>
                    )}

                    {!timesLoading && !timesError && times.length === 0 && (
                      <div className="alert alert-info" role="status">
                        <Clock />
                        <span>
                          No open times for this barber on the chosen date. Try another day.
                        </span>
                      </div>
                    )}

                    {!timesLoading && times.length > 0 && (
                      <div className="time-grid time-grid-compact">
                        {times.map((slot) => (
                          <button
                            type="button"
                            key={slot}
                            className={`time-chip ${newTime === slot ? 'is-selected' : ''}`}
                            aria-pressed={newTime === slot}
                            onClick={() => setNewTime(slot)}
                          >
                            {slot}
                          </button>
                        ))}
                      </div>
                    )}

                    <button
                      type="submit"
                      className="btn btn-primary btn-wide reschedule-submit"
                      disabled={!newTime || updating}
                    >
                      {updating ? (
                        <>
                          <span className="spinner spinner-light" />
                          Updating…
                        </>
                      ) : (
                        <>
                          <Refresh />
                          Update booking
                        </>
                      )}
                    </button>
                  </form>

                  <div className="cancel-row">
                    <span>Can&apos;t make it at all?</span>
                    <button
                      type="button"
                      className="btn-danger"
                      onClick={handleCancel}
                      disabled={cancelling}
                    >
                      {cancelling ? 'Cancelling…' : 'Cancel booking'}
                    </button>
                  </div>
                </div>
              ) : (
                <div className="cancelled-note">
                  <Clock />
                  <div>
                    <strong>This booking was cancelled.</strong>
                    <p>The slot has been released. You can book a fresh appointment any time.</p>
                  </div>
                  <a className="btn btn-primary btn-small" href="#book">
                    Book again
                  </a>
                </div>
              )}
            </div>
          )}

          {!booking && !lookupError && (
            <p className="manage-empty">
              No booking loaded yet. Enter the ID from your confirmation to get started.
            </p>
          )}
        </div>
      </div>
    </section>
  )
}
