Reminder System Basics Quiz
 * Which component is primarily responsible for triggering scheduled notifications at a specific timestamp?
 * A) Cron scheduler / timer queue
 * B) CSS grid layout
 * C) Static HTML bundler
 * D) Markdown linter
 * What is the main benefit of making notification delivery idempotent (using an idempotency key)?
 * A) It disables retries permanently
 * B) It prevents duplicate reminders when retries or network timeouts occur
 * C) It removes the need for timezone storage
 * D) It compresses JSON payloads automatically
 * Which format should be used to store reminder timestamps in a database or API payload?
 * A) Local device clock string without offset
 * B) UTC ISO-8601 timestamp (plus user timezone metadata if recurring)
 * C) Day-of-week integer only
 * D) Raw HTML date input
 * What should a reminder system do when a push notification fails with a temporary 429 or 503 error?
 * A) Drop the reminder immediately without logging
 * B) Retry with exponential backoff and jitter, then route to a dead-letter queue if exhausted
 * C) Block all future reminders for that user
 * D) Restart the database
Answer Key
 * 1-A: Schedulers and delayed/timer queues evaluate due timestamps and dispatch jobs reliably.
 * 2-B: Idempotency keys ensure retries after timeouts or worker restarts do not spam users.
 * 3-B: Storing UTC instants prevents DST and cross-region drift while keeping local recurrence rules explicit.
 * 4-B: Bounded backoff with jitter protects downstream providers and preserves failed jobs for inspection.
