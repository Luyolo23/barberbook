# Test Log

- **Execution date:** 2026-12-09 06:15 (Africa/Johannesburg)
- **Environment:** Python 3.13.5 on Linux
- **Command:** `python scripts/generate_test_log.py` (runs `pytest`)
- **Result:** 86 passed in 1.68s
- **Total:** 86 tests, 86 passed, 0 failed

Generated from actual pytest output; do not edit by hand. Parametrised tests appear once per case.

| Test | What is being tested | Expected result | Actual result | Status |
|---|---|---|---|---|
| `test_availability::test_availability_lists_every_barber_and_service` | Availability returns one entry per active barber and active service. | 3 barbers x 4 services = 12 entries. | Behaved as expected | PASS |
| `test_availability::test_availability_respects_working_hours_and_duration[1-18-08:00-16:30]` | Start times respect opening hours and the service duration. | slots on the 30-minute grid, last slot ends no later than 17:00. | Behaved as expected | PASS |
| `test_availability::test_availability_respects_working_hours_and_duration[2-17-08:00-16:00]` | Start times respect opening hours and the service duration. | slots on the 30-minute grid, last slot ends no later than 17:00. | Behaved as expected | PASS |
| `test_availability::test_availability_respects_working_hours_and_duration[3-18-08:00-16:30]` | Start times respect opening hours and the service duration. | slots on the 30-minute grid, last slot ends no later than 17:00. | Behaved as expected | PASS |
| `test_availability::test_availability_respects_working_hours_and_duration[4-17-08:00-16:00]` | Start times respect opening hours and the service duration. | slots on the 30-minute grid, last slot ends no later than 17:00. | Behaved as expected | PASS |
| `test_availability::test_availability_sunday_is_closed` | Sundays have no availability. | is_open false and an empty list. | Behaved as expected | PASS |
| `test_availability::test_availability_removes_overlapping_slots_for_that_barber_only` | A booking removes exactly the overlapping starts, only for its barber. | with a 10:00-11:00 booking for barber 1, haircut starts 10:00 and 10:30 vanish while 09:30 and 11:00 remain; barber 2 is unaffected. | Behaved as expected | PASS |
| `test_availability::test_availability_accounts_for_new_service_duration` | Longer services are excluded when they would run into a booking. | with a booking at 10:00, a 60-minute service cannot start at 09:30 but can at 09:00. | Behaved as expected | PASS |
| `test_availability::test_cancelled_booking_does_not_block_availability` | Cancelling a booking makes its slots available again. | 10:00 missing while booked, present after cancellation. | Behaved as expected | PASS |
| `test_availability::test_availability_excludes_past_slots_today` | Slots that have already started today are not offered. | at 10:10 the first haircut slot today is 10:30. | Behaved as expected | PASS |
| `test_availability::test_availability_hides_inactive_barbers_and_services` | Inactive barbers and services do not appear. | 2 active barbers x 3 active services = 6 entries. | Behaved as expected | PASS |
| `test_availability::test_availability_validates_query[]` | Availability requires a valid date and valid optional filters. | 400 validation_error. | Behaved as expected | PASS |
| `test_availability::test_availability_validates_query[?date=2026-02-30]` | Availability requires a valid date and valid optional filters. | 400 validation_error. | Behaved as expected | PASS |
| `test_availability::test_availability_validates_query[?date=nonsense]` | Availability requires a valid date and valid optional filters. | 400 validation_error. | Behaved as expected | PASS |
| `test_availability::test_availability_validates_query[?date=2026-12-08&barber_id=x]` | Availability requires a valid date and valid optional filters. | 400 validation_error. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_success` | A valid booking is created and the end time is calculated from the service duration. | 201, status CONFIRMED, start 10:00, end 10:30 for a 30-minute haircut. | Behaved as expected | PASS |
| `test_bookings::test_end_time_uses_each_service_duration` | End time follows the selected service (45 and 60 minute services). | 09:00 + 45 min = 09:45 and 11:00 + 60 min = 12:00. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_missing_fields` | An empty JSON object lists every missing required field. | 400 validation_error with a detail for each of the six required fields. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_malformed_json` | Malformed JSON is rejected without a server error. | 400 with code malformed_json. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_rejects_bad_formats[customer_phone-abc]` | Badly formatted field values are rejected with a field-specific message. | 400 validation_error naming the offending field. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_rejects_bad_formats[customer_phone-123]` | Badly formatted field values are rejected with a field-specific message. | 400 validation_error naming the offending field. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_rejects_bad_formats[booking_date-2026-13-40]` | Badly formatted field values are rejected with a field-specific message. | 400 validation_error naming the offending field. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_rejects_bad_formats[booking_date-08-12-2026]` | Badly formatted field values are rejected with a field-specific message. | 400 validation_error naming the offending field. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_rejects_bad_formats[start_time-25:00]` | Badly formatted field values are rejected with a field-specific message. | 400 validation_error naming the offending field. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_rejects_bad_formats[start_time-9am]` | Badly formatted field values are rejected with a field-specific message. | 400 validation_error naming the offending field. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_rejects_bad_formats[service_id-1]` | Badly formatted field values are rejected with a field-specific message. | 400 validation_error naming the offending field. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_rejects_bad_formats[barber_id-0]` | Badly formatted field values are rejected with a field-specific message. | 400 validation_error naming the offending field. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_rejects_bad_formats[customer_name- ]` | Badly formatted field values are rejected with a field-specific message. | 400 validation_error naming the offending field. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_invalid_service_id` | A service ID that does not exist is rejected. | 422 with code invalid_service. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_invalid_barber_id` | A barber ID that does not exist is rejected. | 422 with code invalid_barber. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_inactive_service_or_barber` | Inactive services and barbers cannot be booked. | 422 inactive_service, then 422 inactive_barber. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_in_past_date` | A booking on a past date is rejected. | 422 with code booking_in_past. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_earlier_today_is_past` | A slot earlier today (already elapsed) is rejected, a later one is allowed. | with the clock at 10:10, 10:00 is 422 and 10:30 is 201. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_outside_business_hours[1-07:30]` | Appointments must fit entirely within 08:00 to 17:00. | 422 with code outside_business_hours. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_outside_business_hours[1-17:00]` | Appointments must fit entirely within 08:00 to 17:00. | 422 with code outside_business_hours. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_outside_business_hours[4-16:30]` | Appointments must fit entirely within 08:00 to 17:00. | 422 with code outside_business_hours. | Behaved as expected | PASS |
| `test_bookings::test_booking_may_end_exactly_at_closing` | An appointment ending exactly at 17:00 is allowed. | 201 for a 60-minute service starting at 16:00. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_on_sunday_rejected` | The shop is closed on Sundays. | 422 with code outside_business_hours. | Behaved as expected | PASS |
| `test_bookings::test_create_booking_start_must_be_on_30_minute_grid` | Start times must be on a 30-minute interval. | 422 with code invalid_start_interval for 10:15. | Behaved as expected | PASS |
| `test_bookings::test_double_booking_identical_time_rejected` | The same barber cannot be booked twice at the identical time. | second request returns 409 slot_unavailable. | Behaved as expected | PASS |
| `test_bookings::test_overlap_new_starts_inside_existing` | A booking starting during an existing longer booking is rejected. | 60-min booking at 10:00; a haircut at 10:30 returns 409. | Behaved as expected | PASS |
| `test_bookings::test_overlap_new_ends_inside_existing` | A booking that starts earlier but runs into an existing one is rejected. | existing 10:00 to 10:30; a 60-min booking at 09:30 returns 409. | Behaved as expected | PASS |
| `test_bookings::test_overlap_new_contains_existing` | A long booking that fully surrounds an existing one is rejected. | existing 10:30 to 11:00; a 60-min booking at 10:00 returns 409. | Behaved as expected | PASS |
| `test_bookings::test_back_to_back_bookings_allowed` | Appointments that touch end-to-start do not overlap. | 10:00 to 10:30, then 10:30 to 11:00 and 09:30 to 10:00 all return 201. | Behaved as expected | PASS |
| `test_bookings::test_different_barbers_same_time_allowed` | Two different barbers may have appointments at the same time. | both bookings return 201. | Behaved as expected | PASS |
| `test_bookings::test_same_barber_different_day_allowed` | Same barber and time on a different date is not a conflict. | 201. | Behaved as expected | PASS |
| `test_bookings::test_concurrent_requests_cannot_double_book` | Simultaneous requests for one slot result in exactly one booking. | eight parallel requests give one 201 and seven 409; one row in the database. | Behaved as expected | PASS |
| `test_bookings::test_get_booking_by_id` | A booking can be retrieved by ID. | 200 with the same booking data. | Behaved as expected | PASS |
| `test_bookings::test_get_invalid_booking_id_returns_404[/api/bookings/9999]` | Unknown or non-numeric booking IDs give a clear 404. | 404 with code booking_not_found. | Behaved as expected | PASS |
| `test_bookings::test_get_invalid_booking_id_returns_404[/api/bookings/abc]` | Unknown or non-numeric booking IDs give a clear 404. | 404 with code booking_not_found. | Behaved as expected | PASS |
| `test_bookings::test_get_invalid_booking_id_returns_404[/api/bookings/0]` | Unknown or non-numeric booking IDs give a clear 404. | 404 with code booking_not_found. | Behaved as expected | PASS |
| `test_bookings::test_get_invalid_booking_id_returns_404[/api/bookings/-1]` | Unknown or non-numeric booking IDs give a clear 404. | 404 with code booking_not_found. | Behaved as expected | PASS |
| `test_bookings::test_list_bookings_for_date` | Listing by date returns only that date's bookings, ordered by start time. | two Tuesday bookings in time order; Wednesday is empty. | Behaved as expected | PASS |
| `test_bookings::test_list_bookings_requires_valid_date` | The date query parameter is required and validated. | 400 when missing and 400 when malformed. | Behaved as expected | PASS |
| `test_bookings::test_cancel_booking_success` | Cancelling a booking sets its status to CANCELLED. | 200 with status CANCELLED; GET shows the same status. | Behaved as expected | PASS |
| `test_bookings::test_cancelled_booking_frees_the_slot` | A cancelled booking no longer blocks the slot. | rebooking the same barber and time after cancelling returns 201. | Behaved as expected | PASS |
| `test_bookings::test_cancel_twice_returns_conflict` | Cancelling an already cancelled booking is reported clearly. | first 200, second 409 booking_cancelled. | Behaved as expected | PASS |
| `test_bookings::test_cancel_unknown_booking_returns_404` | Cancelling a booking that does not exist gives 404. | 404 booking_not_found. | Behaved as expected | PASS |
| `test_bookings::test_reschedule_success` | Rescheduling updates date, start and end time. | 200, booking now Wednesday 14:00 to 14:30, still CONFIRMED. | Behaved as expected | PASS |
| `test_bookings::test_reschedule_start_time_only_keeps_date` | Only the supplied fields change when rescheduling. | date stays Tuesday, start becomes 12:00. | Behaved as expected | PASS |
| `test_bookings::test_reschedule_into_occupied_slot_rejected` | A booking cannot be moved into another booking's slot. | 409 slot_unavailable and the original booking is unchanged. | Behaved as expected | PASS |
| `test_bookings::test_reschedule_overlapping_own_slot_allowed` | A booking never conflicts with itself when rescheduled. | a 60-minute booking at 10:00 can move to 10:30 (200). | Behaved as expected | PASS |
| `test_bookings::test_reschedule_into_slot_freed_by_cancellation` | A cancelled booking's slot can be used by a reschedule. | 200 when moving into a cancelled booking's time. | Behaved as expected | PASS |
| `test_bookings::test_reschedule_applies_creation_rules[changes0-booking_in_past]` | Rescheduling enforces the same rules as creating a booking. | 422 with the matching business rule code. | Behaved as expected | PASS |
| `test_bookings::test_reschedule_applies_creation_rules[changes1-outside_business_hours]` | Rescheduling enforces the same rules as creating a booking. | 422 with the matching business rule code. | Behaved as expected | PASS |
| `test_bookings::test_reschedule_applies_creation_rules[changes2-outside_business_hours]` | Rescheduling enforces the same rules as creating a booking. | 422 with the matching business rule code. | Behaved as expected | PASS |
| `test_bookings::test_reschedule_applies_creation_rules[changes3-invalid_start_interval]` | Rescheduling enforces the same rules as creating a booking. | 422 with the matching business rule code. | Behaved as expected | PASS |
| `test_bookings::test_reschedule_cancelled_booking_rejected` | Cancelled bookings cannot be rescheduled. | 409 booking_cancelled. | Behaved as expected | PASS |
| `test_bookings::test_reschedule_validation_and_unknown_id` | Empty or invalid reschedule payloads and unknown IDs are handled. | 400 for an empty body, 400 for a bad time, 404 for an unknown ID. | Behaved as expected | PASS |
| `test_services::test_health_check` | Health endpoint reports the API and database are up. | 200 with status "ok". | Behaved as expected | PASS |
| `test_services::test_list_services_returns_seeded_services` | GET /api/services lists the four seeded services with duration and price. | 200 and four services with the specified durations and prices. | Behaved as expected | PASS |
| `test_services::test_inactive_service_is_hidden` | Inactive services are not listed. | 200 and the deactivated service is absent from the list. | Behaved as expected | PASS |
| `test_services::test_seeding_is_idempotent` | Re-running database initialisation does not duplicate seed data. | still 4 services and 3 barbers after initialising twice more. | Behaved as expected | PASS |
| `test_services::test_root_returns_api_index` | The root URL printed by the dev server returns a useful API index. | 200 with a health link and the public endpoint list. | Behaved as expected | PASS |
| `test_services::test_root_serves_built_frontend` | When a Vite build exists, `/` serves it and assets are reachable. | index.html at `/`, the JS asset at `/assets/app.js`, and favicon. | Behaved as expected | PASS |
| `test_services::test_unknown_route_returns_json_404` | Unknown URLs return the consistent JSON error format. | 404 with an error object containing code and message. | Behaved as expected | PASS |
| `test_services::test_method_not_allowed_returns_json_and_allow_header` | 405 responses keep the JSON error body and the required Allow header. | 405, error code method_not_allowed and Allow containing GET. | Behaved as expected | PASS |
| `test_validation::test_id_above_sqlite_range_is_a_validation_error` | IDs beyond SQLite's signed 64-bit range must not reach the database layer. | 400 validation_error instead of an OverflowError/500. | Behaved as expected | PASS |
| `test_validation::test_largest_sqlite_id_is_handled_gracefully` | The largest valid SQLite integer is just a service that does not exist. | 422 invalid_service instead of a 500. | Behaved as expected | PASS |
| `test_validation::test_pathologically_nested_json_is_a_validation_error` | Deeply nested JSON triggers RecursionError in the parser and must be a 400. | 400 malformed_json instead of an internal server error. | Behaved as expected | PASS |
| `test_validation::test_oversized_request_body_is_rejected` | Request bodies larger than the configured cap are refused. | 413 with the standard JSON error shape. | Behaved as expected | PASS |
| `test_validation::test_non_ascii_digits_are_rejected[customer_phone-\u0660\u0668\u0662\u0661\u0662\u0663\u0664\u0665\u0666\u0667]` | Non-ASCII decimal digits must not be accepted as dates, times or phones. | 400 validation_error naming the offending field. | Behaved as expected | PASS |
| `test_validation::test_non_ascii_digits_are_rejected[start_time-1\u0660:00]` | Non-ASCII decimal digits must not be accepted as dates, times or phones. | 400 validation_error naming the offending field. | Behaved as expected | PASS |
| `test_validation::test_non_ascii_digits_are_rejected[booking_date-\u0662\u0660\u0662\u0666-12-08]` | Non-ASCII decimal digits must not be accepted as dates, times or phones. | 400 validation_error naming the offending field. | Behaved as expected | PASS |
| `test_validation::test_non_ascii_id_is_not_treated_as_a_real_id` | Only ASCII digits form valid IDs, in paths and query parameters. | 404 for the path ID and 400 for the query parameter. | Behaved as expected | PASS |
| `test_validation::test_lone_surrogates_in_text_are_rejected` | JSON can encode unpaired surrogates, but they cannot be stored as UTF-8. | 400 validation_error instead of a UnicodeEncodeError/500. | Behaved as expected | PASS |
