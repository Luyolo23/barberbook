# BarberBook – Design

## 1. Project overview

BarberBook is a REST API for small Johannesburg barbershops that currently take bookings over WhatsApp. It lets customers view services, check availability, and create, list, reschedule and cancel appointments, while guaranteeing a barber is never double-booked and nothing is booked in the past or outside business hours.

Scope: Flask REST API plus a responsive React + TypeScript single-page frontend. There is no authentication, payment or notification.

## 2. Architecture

A layered Flask application built with the application factory pattern (`create_app`).

| Layer | Location | Responsibility |
|---|---|---|
| Frontend | `frontend/src/` | React SPA: service menu, guided booking, booking management, responsive layout |
| Routes | `src/routes/` | HTTP only: read request, call validators and services, return JSON |
| Validation | `src/utils/validators.py` | Format checks on input (types, dates, times, phone numbers, IDs) |
| Business logic | `src/services/` | Booking rules, transactions, availability; `schedule.py` holds pure rule functions |
| Data access | `src/database.py` | Connections, schema, seeding, transaction helper (parameterised `sqlite3`) |
| Config & errors | `src/config.py`, `src/errors.py` | Business hours/timezone constants; typed exceptions mapped to HTTP statuses |

Requests flow Route → Validator → Service → Database. Services raise `ApiError` subclasses and one error handler turns them into a uniform JSON body. Unexpected exceptions and database errors are logged server-side and returned as a generic message, so internals are never exposed.

**Dates and time.** Every date and time is local business time in `Africa/Johannesburg` (UTC+2, no daylight saving). Clients send `booking_date` (`YYYY-MM-DD`) and `start_time` (`HH:MM`, 24-hour) without offsets. "Now" for the past-booking check comes from an injectable clock (`app.config["CLOCK"]`), which defaults to the current Johannesburg time and is frozen in tests. Only `created_at`/`updated_at` carry an offset (`+02:00`).

## 3. Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | React app when `frontend/dist` is built, otherwise a JSON endpoint index |
| GET | `/api/health` | Health check (also verifies the database) |
| GET | `/api/services` | List active services |
| GET | `/api/availability?date=YYYY-MM-DD` | Available start times per barber and service (optional `barber_id`, `service_id`) |
| POST | `/api/bookings` | Create a booking |
| GET | `/api/bookings?date=YYYY-MM-DD` | List bookings (including cancelled) for a date |
| GET | `/api/bookings/{id}` | Retrieve a booking |
| PATCH | `/api/bookings/{id}` | Reschedule (`booking_date` and/or `start_time`) |
| PATCH | `/api/bookings/{id}/cancel` | Cancel a booking |

Status codes: `200`/`201` success; `400` malformed or invalid input; `404` unknown booking or route; `409` conflict (slot taken, already cancelled); `413` request body too large; `422` business-rule violation (past, closed, inactive, off-grid start); `503` database busy; `500` unexpected.

### Frontend

The single-page app lives in `frontend/` and uses React 19, TypeScript and Vite. `App.tsx` loads the service catalogue once and composes the hero, booking wizard, service menu and booking manager. The typed client in `lib/api.ts` is the only place that calls the API.

- **Development:** Vite runs on port 5173 and proxies `/api` to Flask on port 5000, so the browser sees one origin and no CORS configuration is needed.
- **Production:** `npm run build` writes `frontend/dist`. Flask serves that `index.html` at `/` and hashed assets under `/assets/`; if the build is absent, `/` falls back to the JSON endpoint index.
- **Booking flow:** changing the service or date triggers `GET /api/availability`; confirming sends `POST /api/bookings`. The success card exposes the booking ID and opens the manager.
- **Management:** bookings are looked up by ID, rescheduled from live availability with `PATCH /api/bookings/{id}`, and cancelled with `PATCH /api/bookings/{id}/cancel`.
- **Visual system:** brown `#3B2418`, cream `#F2E8DA` and baby blue `#8EC5FF` are CSS variables; the layout collapses from a two-column desktop view to a single mobile column and uses a collapsible header menu.

## 4. Database schema

```mermaid
erDiagram
    services ||--o{ bookings : "booked as"
    barbers  ||--o{ bookings : "performs"
    services { int id PK
               text name UK
               int duration_minutes
               int price
               int is_active }
    barbers  { int id PK
               text name UK
               int is_active }
    bookings { int id PK
               text customer_name
               text customer_phone
               int service_id FK
               int barber_id FK
               text booking_date
               text start_time
               text end_time
               text status
               text created_at
               text updated_at }
```

- Foreign keys are enforced (`PRAGMA foreign_keys = ON`).
- `CHECK` constraints: `status IN ('CONFIRMED','CANCELLED')`, `is_active IN (0,1)`, `duration_minutes > 0`, `end_time > start_time`.
- Indexes: `(barber_id, booking_date, status)` for the overlap check and availability; `(booking_date)` for listings.
- Times are zero-padded `HH:MM` text, so string comparison equals time comparison.
- Prices are whole rand (integers).
- Seeding uses `UNIQUE(name)` with `INSERT OR IGNORE`, so repeated initialisation never duplicates data.

## 5. Booking flow

```mermaid
flowchart TD
    A[POST /api/bookings] --> B{Valid JSON and fields?}
    B -- no --> E1[400 validation_error]
    B -- yes --> C[BEGIN IMMEDIATE]
    C --> D{Service and barber exist and active?}
    D -- no --> E2[422 and ROLLBACK]
    D -- yes --> F{Open day, 30-min grid, fits 08:00-17:00, in future?}
    F -- no --> E3[422 and ROLLBACK]
    F -- yes --> G{Overlap with CONFIRMED booking for this barber?}
    G -- yes --> E4[409 slot_unavailable and ROLLBACK]
    G -- no --> H[INSERT booking with calculated end_time]
    H --> I[COMMIT]
    I --> J[201 Created]
```

Rescheduling follows the same path, with two differences: the booking must exist and be `CONFIRMED`, and the booking itself is excluded from the overlap check.

## 6. How double-booking prevention works

1. **Interval overlap, not start-time equality.** A new appointment `[new_start, new_end)` conflicts with an existing one when `existing_start < new_end AND new_start < existing_end`. This catches identical, partial and containing overlaps while allowing back-to-back appointments (a 10:00-10:30 booking does not block 10:30). The check runs in SQL for writes, and the same function drives availability.
2. **Scope.** Only `CONFIRMED` bookings for the **same barber** count, so cancelled bookings free the slot and different barbers can overlap. On reschedule the booking's own ID is excluded.
3. **Atomicity.** SQLite's default transactions are deferred: both of two concurrent requests could read "slot free" before either writes. Booking and rescheduling therefore use `BEGIN IMMEDIATE`, which takes the database write lock *before* the check. Competing writers wait and the second one sees the first one's row, returning 409. The connection timeout is 10 seconds; if exceeded the API returns 503.
4. **Verified** by an automated test (8 parallel requests, exactly one succeeds) and manually across two gunicorn worker processes.

## 7. Design decisions and trade-offs

| Decision | Reason | Trade-off |
|---|---|---|
| SQLite + `sqlite3`, no ORM | Required stack; zero setup | Single-writer database; fine for one shop, not for high write volume |
| `BEGIN IMMEDIATE` instead of a unique constraint | Overlap cannot be expressed as a unique key | Serialises all writes (acceptable at this scale) |
| Autocommit connections with explicit transactions | Makes transaction boundaries visible in code | Slightly more code than implicit transactions |
| 400 vs 422 vs 409 | 400 = bad format, 422 = valid but breaks a rule, 409 = state conflict | Clients must handle three error classes |
| Nonexistent/inactive service or barber → 422 | The URL is valid; the *referenced data* is not | Some APIs would use 404 |
| Local time only, no offsets in requests | Single-location shop; simplest correct model | Not suitable for multi-timezone use |
| gunicorn in Docker | Flask's dev server is not for production | One extra dependency |
| Injectable clock | Deterministic past-booking and availability tests | Small extra config key |
| Reschedule changes date/time only | Matches the requirement; changing barber/service is a new booking | Customers must cancel and rebook to change barber |
