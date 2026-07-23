import json
import logging
import time

from sqlalchemy.orm import Session

from app.models import Record, ErrorRecord
from app.source import DataSource
from app.validator import validate_record, parse_updated_at
from app.checkpoints import get_checkpoint, update_checkpoint
from app.retry import fetch_from_index_with_retry

logger = logging.getLogger(__name__)


class ETLPipeline:

    def __init__(self, db: Session):
        self.db = db
        self.source = DataSource()

    def run(self):
        """
        Run the ETL pipeline.
        """

        logger.info("Starting ETL pipeline...")

        start_time = time.perf_counter()

        inserted = 0
        updated = 0
        skipped = 0
        errors = 0

        start_index = get_checkpoint(self.db)

        logger.info("Resuming from index %s", start_index)

        records = fetch_from_index_with_retry(
            self.source,
            start_index
        )

        for index, record in records:

            self.source.respect_rate_limit()

            try:

                result = self.process_record(record)

                if result == "inserted":
                    inserted += 1

                elif result == "updated":
                    updated += 1

                elif result == "skipped":
                    skipped += 1

                elif result == "error":
                    errors += 1

                # Save checkpoint only after successful processing
                update_checkpoint(
                    self.db,
                    index + 1
                )

            except Exception:

                self.db.rollback()

                logger.exception(
                    "Unexpected error while processing record %s",
                    record.get("id")
                )

        elapsed = time.perf_counter() - start_time

        logger.info("Pipeline finished.")

        logger.info(
            "Summary -> inserted=%d updated=%d skipped=%d errors=%d",
            inserted,
            updated,
            skipped,
            errors
        )

        logger.info(
            "Processed %d records in %.2f seconds",
            inserted + updated + skipped + errors,
            elapsed
        )

    def process_record(self, record: dict):

        valid, reason = validate_record(record)

        if not valid:
            self.save_error(record, reason)
            return "error"

        incoming_date = parse_updated_at(record)

        existing = (
            self.db.query(Record)
            .filter(Record.id == record["id"])
            .first()
        )

        try:

            # INSERT
            if existing is None:

                new_record = Record(
                    id=record["id"],
                    name=record["name"],
                    email=record["email"],
                    updated_at=incoming_date
                )

                self.db.add(new_record)
                self.db.commit()

                logger.info(
                    "Inserted record %s",
                    record["id"]
                )

                return "inserted"

            # UPDATE
            if incoming_date > existing.updated_at:

                existing.name = record["name"]
                existing.email = record["email"]
                existing.updated_at = incoming_date

                self.db.commit()

                logger.info(
                    "Updated record %s",
                    record["id"]
                )

                return "updated"

            # SKIP
            logger.info(
                "Skipped older version of record %s",
                record["id"]
            )

            return "skipped"

        except Exception:
            self.db.rollback()
            raise

    def save_error(self, record, reason):

        try:

            error = ErrorRecord(
                payload=json.dumps(record),
                reason=reason
            )

            self.db.add(error)
            self.db.commit()

            logger.warning(
                "Malformed record %s isolated: %s",
                record.get("id"),
                reason
            )

        except Exception:
            self.db.rollback()
            raise