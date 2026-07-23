from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime

from app.database import Base


class Record(Base):
    """
    The main table where valid data is loaded.
    id is the primary key and ensures uniqueness.
    updated_at is used for idempotency (we do not overwrite
    a newer version with an older one).
    """
    __tablename__ = "records"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(255), nullable=False)

    email = Column(String(255), nullable=False)

    updated_at = Column(DateTime, nullable=False)


class ErrorRecord(Base):
    """
    Table for invalid records (dead-letter).
    The pipeline continues even if such errors occur.
    """
    __tablename__ = "errors"

    id = Column(Integer, primary_key=True, autoincrement=True)

    payload = Column(Text, nullable=False)

    reason = Column(String(500), nullable=False)

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )


class Checkpoint(Base):
    """
    Stores the last index processed from the source.
    Allows the pipeline to resume after a restart.
    """
    __tablename__ = "checkpoint"

    id = Column(Integer, primary_key=True, default=1)

    last_processed_index = Column(
        Integer,
        default=0,
        nullable=False
    )