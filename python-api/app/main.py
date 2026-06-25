from fastapi import Depends, FastAPI, HTTPException, Query

from app.models import AggregateResult, RecordIn, RecordOut
from app.repository import PostgresRecordRepository

app = FastAPI(title="Distributed Data Infrastructure Engine")
repository = PostgresRecordRepository()


def get_repository():
    return repository


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/records", status_code=201)
def upsert_records(
    records: list[RecordIn],
    repo=Depends(get_repository),
) -> dict[str, int]:
    return {"upserted": repo.upsert_many(records)}


@app.get("/records", response_model=list[RecordOut])
def list_records(
    region: str | None = None,
    category: str | None = None,
    search: str | None = None,
    limit: int = Query(default=50, ge=1, le=500),
    repo=Depends(get_repository),
):
    return repo.list_records(region=region, category=category, search=search, limit=limit)


@app.get("/aggregate", response_model=AggregateResult)
def aggregate(
    field: str = Query(default="category"),
    repo=Depends(get_repository),
):
    try:
        return repo.aggregate(field)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

