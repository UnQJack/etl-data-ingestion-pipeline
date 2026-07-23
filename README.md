# ETL Data Ingestion Pipeline

## Overview

This project implements a resilient ETL data ingestion pipeline.

The pipeline consumes data from a simulated external source, validates and transforms the records, and stores them in PostgreSQL.

The implementation handles:

- at-least-once delivery
- duplicate records
- record versioning using `updated_at`
- transient source failures with retry and exponential backoff
- rate limiting
- malformed record isolation using an errors table
- checkpoint-based resume after interruption

## Architecture

The pipeline consists of:

- FastAPI application
- PostgreSQL database
- Simulated external data source
- ETL processing layer

Flow:

```text
                 Simulated Data Source
                          |
                          v
                       Extract
                          |
                          v
                     Validation
                          |
                 +--------+--------+
                 |                 |
                 v                 v
              Valid             Invalid
             Records            Records
                 |                 |
                 v                 v
             PostgreSQL        Error Table
                 |
                 v
          Checkpoint Update
```

## Technologies

- Python 3.12
- FastAPI
- SQLAlchemy
- PostgreSQL 16
- Docker Compose
- Tenacity (retry mechanism)
- Pytest

## Running the project

Requirements:

- Docker
- Docker Compose

Start the application:

```bash
docker compose up --build
```

The API will be available at:

```bash
http://localhost:8000
```

## API Endpoints

Get pipeline statistics:

```bash
curl http://localhost:8000/stats
```

Example response:

```bash
{
  "loaded_records": 1,
  "error_records": 1
}
```

Get successfully loaded records:

```bash
curl http://localhost:8000/records
```

Example:

```bash
[
  {
    "id": 1,
    "name": "Alice Updated",
    "email": "alice@test.com",
    "updated_at": "2026-07-22T10:00:00"
  }
]
```

Get malformed records:

```bash
curl http://localhost:8000/errors
```

Example:

```bash
[
  {
    "id":1,
    "reason":"Field 'name' must be a string"
  }
]
```

## Database tables

The pipeline uses the following tables:

records

Stores successfully processed records.

Features:

unique record ID
version control using updated_at
prevents duplicate inserts
error_records

Dead-letter table containing malformed records.

Stores:

original payload
validation error reason
timestamp
checkpoints

Stores the last successfully processed position.

Used for resuming the pipeline after interruptions.

## Running tests

Tests are executed inside the application container:

```bash
docker compose exec app python -m pytest -v
```

Expected result:

```bash
4 passed
```

Project structure:

```bash
app/
 ├── api.py
 ├── database.py
 ├── models.py
 ├── pipeline.py
 ├── retry.py
 ├── source.py
 ├── validator.py
 ├── checkpoints.py
 └── main.py

tests/
 ├── test_validator.py
 ├── test_retry.py
 └── test_idempotency.py

simulated_source/
 └── data.json

Dockerfile
docker-compose.yml
requirements.txt
README.md
DECISIONS.md
```