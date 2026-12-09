const TIMEZONE = 'Africa/Johannesburg'

/** Today's date in Johannesburg, as YYYY-MM-DD. */
export function todayISO(): string {
  return new Intl.DateTimeFormat('en-CA', {
    timeZone: TIMEZONE,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  }).format(new Date())
}

/** Current local time in Johannesburg as minutes since midnight. */
function nowMinutes(): number {
  const parts = new Intl.DateTimeFormat('en-GB', {
    timeZone: TIMEZONE,
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  }).formatToParts(new Date())
  const hour = Number(parts.find((part) => part.type === 'hour')?.value ?? 0)
  const minute = Number(parts.find((part) => part.type === 'minute')?.value ?? 0)
  return hour * 60 + minute
}

function parts(isoDate: string): [number, number, number] {
  const [year, month, day] = isoDate.split('-').map(Number)
  return [year, month, day]
}

export function addDays(isoDate: string, days: number): string {
  const [year, month, day] = parts(isoDate)
  const date = new Date(Date.UTC(year, month - 1, day + days))
  return date.toISOString().slice(0, 10)
}

export function weekday(isoDate: string): number {
  const [year, month, day] = parts(isoDate)
  return new Date(Date.UTC(year, month - 1, day)).getUTCDay()
}

export function isSunday(isoDate: string): boolean {
  return weekday(isoDate) === 0
}

/** Default to today while there are still slots, otherwise the next open day. */
export function defaultBookingDate(): string {
  let date = todayISO()
  if (isSunday(date) || nowMinutes() >= 17 * 60) {
    date = addDays(date, 1)
    while (isSunday(date)) date = addDays(date, 1)
  }
  return date
}

export function maxBookingDate(): string {
  return addDays(todayISO(), 60)
}

export function formatDate(isoDate: string, long = false): string {
  const [year, month, day] = parts(isoDate)
  const date = new Date(year, month - 1, day, 12)
  return date.toLocaleDateString('en-ZA', {
    weekday: long ? 'long' : 'short',
    day: 'numeric',
    month: long ? 'long' : 'short',
    year: 'numeric',
  })
}

export function formatDateTimeStamp(iso: string): string {
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return iso
  return date.toLocaleString('en-ZA', {
    timeZone: TIMEZONE,
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function formatMoney(amount: number): string {
  return new Intl.NumberFormat('en-ZA', {
    style: 'currency',
    currency: 'ZAR',
    maximumFractionDigits: 0,
    minimumFractionDigits: 0,
  }).format(amount)
}

export function initials(name: string): string {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .map((part) => part[0])
    .slice(0, 2)
    .join('')
    .toUpperCase()
}
