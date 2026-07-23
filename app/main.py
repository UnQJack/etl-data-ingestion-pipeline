import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import router
from app.database import create_tables, SessionLocal
from app.pipeline import ETLPipeline

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.info("Creating database tables...")

    create_tables()

    db = SessionLocal()

    try:
        logging.info("Starting ETL pipeline...")

        pipeline = ETLPipeline(db)
        pipeline.run()

        logging.info("Pipeline finished.")

        yield

    finally:
        db.close()


app = FastAPI(
    title="ETL Pipeline",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(router)