# Architecture Decisions

## Data source simulation

A simulated data source was implemented instead of integrating with a real external API.

The purpose was to reproduce common real-world ingestion scenarios:

- at-least-once delivery
- duplicated records
- newer and older record versions
- transient failures
- rate limiting
- malformed records

The simulated source uses deterministic data, making the pipeline easier to test and reproduce.

---

## Technology choices

### Python

Python was chosen because it provides a mature ecosystem for:

- ETL pipelines
- backend services
- automation
- data processing

It also allows fast development and easy integration with databases and APIs.

### FastAPI

FastAPI was selected to expose HTTP endpoints for monitoring the pipeline results.

It provides a lightweight API layer with good performance and simple integration.

### PostgreSQL

PostgreSQL was selected as the destination data store because it provides:

- reliable persistence
- transactional operations
- consistency guarantees
- indexing capabilities

SQLAlchemy was used as the ORM layer for database interaction.

---

## ETL pipeline design

The pipeline follows a simple Extract → Validate → Load flow.

1. Extract:
   - Reads records from the simulated external source.
   - Applies retry logic for temporary failures.
   - Respects source rate limits.

2. Validate:
   - Checks required fields.
   - Validates data types and formats.
   - Separates malformed records.

3. Load:
   - Inserts new records.
   - Updates existing records only when a newer version is received.

---

## Idempotency strategy

The pipeline uses the record `id` as the unique identifier.

When processing a record:

- if the record does not exist, it is inserted
- if the incoming `updated_at` value is newer, the existing record is updated
- if an older version is received, it is ignored

This prevents duplicate records and avoids reverting data to an older state.

---

## Retry strategy

Transient failures are handled using exponential backoff retries.

Retries are applied for:

- temporary source errors
- rate limit errors

A maximum retry count is configured to prevent infinite retry loops.

---

## Malformed records handling

Invalid records are not silently ignored.

Instead, they are stored in a dedicated `error_records` table containing:

- original payload
- validation error reason
- creation timestamp

This allows later analysis or reprocessing.

---

## Resume after interruption

The pipeline uses a checkpoint table to store the last successfully processed position.

After restart:

- the checkpoint value is loaded
- processing resumes from the previous position

This prevents data loss and avoids unnecessary reprocessing.

---

## Simplifications and trade-offs

Due to the limited implementation time, some production-level features were simplified:

- The external source is simulated instead of using a real API or message broker.
- Checkpointing uses an index-based offset instead of a distributed offset system.
- The pipeline runs as a single worker instead of a distributed processing architecture.

In a production environment, these components could be replaced with:

- Kafka, SQS, or Pub/Sub for event ingestion
- distributed checkpoint management
- multiple workers with coordination
- monitoring, metrics, and alerting systems