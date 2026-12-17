
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from src.models.domain import ProcessEventBatch
from src.services.process_service import ProcessService


service = ProcessService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        service.repository.verify_connection()
        service.repository.create_constraints()
    except Exception as error:
        print(f"Neo4j startup warning: {error}")

    yield

    service.close()


app = FastAPI(
    title="EDTE Process Trace Engine",
    description="Team 3 - Operational Layer",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {
        "message": "EDTE Process Trace Engine",
        "team": "Team 3",
        "component": "Event & Process Trace Engine"
    }


@app.get("/health")
def health():
    try:
        service.repository.verify_connection()
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


@app.post("/events/ingest")
def ingest_events(batch: ProcessEventBatch):

    trace_ids = {
        event.trace_id for event in batch.events
    }

    if len(trace_ids) != 1:
        raise HTTPException(
            status_code=400,
            detail="All events in a batch must belong to one trace"
        )

    try:
        return service.ingest_events(batch.events)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.get("/traces/{trace_id}")
def inspect_trace(trace_id: str):

    try:
        return service.reconstruct_trace(trace_id)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.get("/traces/{trace_id}/loops")
def inspect_loops(trace_id: str):

    try:
        return service.detect_loops(trace_id)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.get("/traces/{trace_id}/bottlenecks")
def inspect_bottlenecks(trace_id: str):

    try:
        return service.detect_bottlenecks(trace_id)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
