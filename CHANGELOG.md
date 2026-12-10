# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Responsive React + TypeScript frontend (Vite) with a guided booking flow, live availability, service menu and booking management.
- Flask serves the built frontend at `/` when `frontend/dist` exists, and serves a JSON endpoint index otherwise.
- Frontend build job in CI and a multi-stage Docker build that compiles the React app.
- Root endpoint and tests covering both the JSON index and the built frontend.

### Fixed
- Reject IDs outside SQLite's signed 64-bit range as invalid input instead of crashing with a 500.
- Return `400 malformed_json` for pathologically nested request bodies instead of a 500.
- Reject non-ASCII digits and unpaired Unicode surrogates in input fields.
- Cap request bodies at 64 KiB (`413`) and distinguish database contention (`503`) from other database faults (`500`).

## [1.0.0] - 2026-12-06

### Added
- SQLite schema (`services`, `barbers`, `bookings`) with constraints and indexes, plus idempotent seeding of four services and three barbers (feature/database-setup).
- Flask application factory, consistent JSON error format and `GET /api/health` (feature/database-setup).
- Booking endpoints: create, list by date, retrieve, reschedule and cancel; `GET /api/services` (feature/booking-endpoints).
- Interval-overlap double-booking prevention inside `BEGIN IMMEDIATE` transactions (feature/booking-endpoints).
- `GET /api/availability` with working-hours, duration, past-slot and existing-booking awareness (feature/availability).
- pytest suite with isolated temporary databases and a generated `docs/test-log.md` (feature/automated-tests).
- Dockerfile (non-root, volume for `/data`) and GitHub Actions CI (feature/docker-ci).
- README and `docs/design.md` (feature/documentation).
