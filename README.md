# BarberBook

[![CI](https://github.com/Luyolo23/barberbook/actions/workflows/ci.yml/badge.svg)](https://github.com/Luyolo23/barberbook/actions/workflows/ci.yml)



A REST API for booking barber appointments, built with Python, Flask and SQLite.

## Problem statement

Small barbershops in Johannesburg often manage appointments over WhatsApp. That leads to double bookings, missed appointments and no clear view of availability. BarberBook gives them an API that enforces the booking rules automatically.

## Features

- View services, check availability per barber and service, and list bookings by date
- Create, reschedule and cancel bookings
- Double-booking prevention using interval-overlap logic inside `BEGIN IMMEDIATE` transactions
- Rejects past bookings, bookings outside 08:00 to 17:00 (Mon to Sat; Sunday closed), inactive services or barbers, and off-grid start times (30-minute intervals)
- Consistent JSON responses and descriptive error messages; no internal errors exposed
- Automated pytest suite, GitHub Actions CI and a Docker image

## Technology stack

Python 3.12, Flask, SQLite (`sqlite3`), pytest, gunicorn (production server in Docker), Docker, GitHub Actions.

## Project structure

```
src/
  app.py                  application factory, error handlers
  config.py               business hours, timezone, settings
  database.py             connections, schema, seeding, transactions
  errors.py               API exception types
  routes/                 health, services, availability, bookings
  services/               booking_service, availability_service, schedule (pure rules)
  utils/                  validators, timeutils
tests/                    pytest suite (temporary SQLite databases)
docs/                     design.md, test-log.md
scripts/                  generate_test_log.py
.github/workflows/ci.yml  CI pipeline
Dockerfile, requirements.txt, CHANGELOG.md
```

## Prerequisites

- Python 3.12+ and Git
- Docker (optional, for the container workflow)

## Local installation

```bash
git clone https://github.com/Luyolo23/barberbook.git
cd barberbook
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Environment configuration

| Variable | Default | Purpose |
|---|---|---|
| `BARBERBOOK_DB` | `barberbook.db` | SQLite file path |
| `BARBERBOOK_HOST` | `127.0.0.1` | Host for `python -m src.app` |
| `BARBERBOOK_PORT` | `5000` | Port for `python -m src.app` |

Business hours, slot interval, timezone and the 64 KiB request-body limit live in `src/config.py`.

## Database initialisation

Automatic: the schema is created and seeded (4 services, 3 barbers) every time the app starts, and repeating it never duplicates data. To initialise without starting the server:

```bash
python -m src.database
```

## Starting the application

```bash
python -m src.app
```

The API is then available at http://127.0.0.1:5000. Opening that root URL returns a JSON index of the endpoints; the health check is at http://127.0.0.1:5000/api/health.

## Docker

1. **Install Docker:** https://docs.docker.com/get-docker/ (Docker Desktop on Windows/macOS; Docker Engine on Linux). Check with `docker --version`.
2. **Build:** `docker build -t barberbook .`
3. **Run (with persistent data):**
   ```bash
   docker run -d --name barberbook -p 5000:5000 -v barberbook-data:/data barberbook
   ```
4. **Access:** http://localhost:5000/api/health
5. **Persistence:** the database lives at `/data/barberbook.db` inside the container. The named volume `barberbook-data` keeps it when the container is removed. Use `docker volume rm barberbook-data` to wipe it.
6. **Troubleshooting**
   - *Port already in use:* map another host port, e.g. `-p 8080:5000`.
   - *Cannot connect to the Docker daemon:* start Docker Desktop / the Docker service.
   - *`unable to open database file` with a bind mount:* the container runs as UID 1000, so make the host folder writable by it (`chown 1000 ./data`) or use a named volume.
   - *Container exits immediately:* inspect `docker logs barberbook`.
   - *Health status:* `docker ps` shows `healthy` once `/api/health` responds.

## API documentation

All dates and times are local Johannesburg time (`Africa/Johannesburg`): `booking_date` is `YYYY-MM-DD`, `start_time` is 24-hour `HH:MM`, and no UTC offsets are sent. Success responses are `{"data": ...}`; errors are `{"error": {"code", "message", "details"}}`.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | JSON index of the public endpoints |
| GET | `/api/health` | Health check |
| GET | `/api/services` | List active services |
| GET | `/api/availability?date=YYYY-MM-DD` | Available start times (optional `barber_id`, `service_id`) |
| POST | `/api/bookings` | Create a booking |
| GET | `/api/bookings?date=YYYY-MM-DD` | List bookings for a date |
| GET | `/api/bookings/{id}` | Retrieve a booking |
| PATCH | `/api/bookings/{id}` | Reschedule (`booking_date` and/or `start_time`) |
| PATCH | `/api/bookings/{id}/cancel` | Cancel a booking |

Error statuses: `400` invalid input, `404` not found, `409` slot taken / already cancelled, `413` request body too large, `422` rule violation (past, closed, outside hours, inactive, off-grid start), `503` database busy.

### Example: check availability

```bash
curl "http://localhost:5000/api/availability?date=2026-12-08&barber_id=1&service_id=1"
```
```json
{"data": {"date": "2026-12-08", "is_open": true, "availability": [
  {"barber_id": 1, "barber_name": "Thabo Mokoena", "service_id": 1, "service_name": "Haircut",
   "duration_minutes": 30, "available_start_times": ["08:00", "08:30", "09:00", "..."]}]}}
```

### Example: create a booking

```bash
curl -X POST http://localhost:5000/api/bookings -H "Content-Type: application/json" -d '{
  "customer_name": "Sibusiso Khumalo", "customer_phone": "0821234567",
  "service_id": 1, "barber_id": 1, "booking_date": "2026-12-08", "start_time": "10:00"}'
```
Response `201`:
```json
{"data": {"id": 1, "customer_name": "Sibusiso Khumalo", "customer_phone": "0821234567",
  "service_id": 1, "service_name": "Haircut", "price": 120,
  "barber_id": 1, "barber_name": "Thabo Mokoena",
  "booking_date": "2026-12-08", "start_time": "10:00", "end_time": "10:30",
  "status": "CONFIRMED",
  "created_at": "2026-12-07T07:00:00+02:00", "updated_at": "2026-12-07T07:00:00+02:00"}}
```

### Example: slot already taken

Booking the same barber again at an overlapping time returns `409`:
```json
{"error": {"code": "slot_unavailable",
  "message": "That barber already has an appointment overlapping this time.", "details": []}}
```

### Example: validation error

`400` lists each problem by field:
```json
{"error": {"code": "validation_error", "message": "Invalid booking data.",
  "details": [{"field": "customer_phone", "message": "must contain 9 to 15 digits, optionally starting with +"},
              {"field": "service_id", "message": "is required"}]}}
```

### Example: reschedule and cancel

```bash
curl -X PATCH http://localhost:5000/api/bookings/1 -H "Content-Type: application/json" \
  -d '{"booking_date": "2026-12-09", "start_time": "14:00"}'
curl -X PATCH http://localhost:5000/api/bookings/1/cancel
```

All endpoints can be called from Postman using the same URLs and JSON bodies.

## Running the tests

```bash
pytest -v
python scripts/generate_test_log.py   # re-runs the tests and rewrites docs/test-log.md
```

Tests use a temporary SQLite database per test and a frozen clock, so they never touch real data and do not depend on today's date.

## Known limitations

- Single location, single timezone; no per-barber schedules, breaks or public holidays.
- Bookings are not tied to an account: no authentication, so anyone can view or cancel any booking by ID.
- Rescheduling changes date/time only (not barber or service).
- SQLite serialises writes; this suits a single shop, not high-volume use. Run one container instance per database file.
- Phone numbers are format-checked only (9 to 15 digits), not verified. No notifications or payments (out of scope).
