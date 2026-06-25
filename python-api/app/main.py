import time

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response

from app.metrics import metrics
from app.models import AggregateResult, RecordIn, RecordOut
from app.repository import PostgresRecordRepository

app = FastAPI(title="Distributed Data Infrastructure Engine")
repository = PostgresRecordRepository()


def get_repository():
    return repository


@app.middleware("http")
async def collect_request_metrics(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - start) * 1000
    metrics.increment("http_requests_total")
    metrics.increment(f"http_status_{response.status_code}_total")
    metrics.observe_ms("http_request_duration", elapsed_ms)
    return response


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/metrics")
def read_metrics() -> Response:
    return Response(metrics.render_prometheus(), media_type="text/plain")


@app.post("/records", status_code=201)
def upsert_records(
    records: list[RecordIn],
    repo=Depends(get_repository),
) -> dict[str, int]:
    count = repo.upsert_many(records)
    metrics.increment("records_upserted_total", count)
    return {"upserted": count}


@app.get("/records", response_model=list[RecordOut])
def list_records(
    region: str | None = None,
    category: str | None = None,
    search: str | None = None,
    limit: int = Query(default=50, ge=1, le=500),
    repo=Depends(get_repository),
):
    metrics.increment("record_queries_total")
    return repo.list_records(region=region, category=category, search=search, limit=limit)


@app.get("/aggregate", response_model=AggregateResult)
def aggregate(
    field: str = Query(default="category"),
    repo=Depends(get_repository),
):
    try:
        metrics.increment("aggregate_queries_total")
        return repo.aggregate(field)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
