from sqlalchemy.orm import Session

from app.models import Checkpoint


def get_checkpoint(db: Session) -> int:
    """
    Returns the last processed index.

    If a checkpoint does not yet exist, it creates one with a value of 0.
    """

    checkpoint = db.query(Checkpoint).filter(Checkpoint.id == 1).first()

    if checkpoint is None:
        checkpoint = Checkpoint(
            id=1,
            last_processed_index=0
        )

        db.add(checkpoint)
        db.commit()
        db.refresh(checkpoint)

    return checkpoint.last_processed_index


def update_checkpoint(db: Session, index: int) -> None:
    """
    Update the last processed index.
    """

    checkpoint = db.query(Checkpoint).filter(Checkpoint.id == 1).first()

    if checkpoint is None:
        checkpoint = Checkpoint(
            id=1,
            last_processed_index=index
        )

        db.add(checkpoint)

    else:
        checkpoint.last_processed_index = index

    db.commit()


def reset_checkpoint(db: Session) -> None:
    """
    Resets the checkpoint to 0.
    Useful for testing.
    """

    checkpoint = db.query(Checkpoint).filter(Checkpoint.id == 1).first()

    if checkpoint is None:
        checkpoint = Checkpoint(
            id=1,
            last_processed_index=0
        )

        db.add(checkpoint)

    else:
        checkpoint.last_processed_index = 0

    db.commit()