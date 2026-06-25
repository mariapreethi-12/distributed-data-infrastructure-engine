from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class RecordIn(BaseModel):
    id: str = Field(min_length=1)
    category: str = Field(min_length=1)
    region: str = Field(min_length=1)
    source_system: str = Field(min_length=1)
    event_time: datetime
    score: float = Field(ge=0)
    title: str = Field(min_length=1)
    payload: dict[str, Any] = Field(default_factory=dict)

    @property
    def search_text(self) -> str:
        return " ".join(
            [self.id, self.category, self.region, self.source_system, self.title]
        ).lower()


class RecordOut(RecordIn):
    pass


class AggregateResult(BaseModel):
    field: str
    buckets: dict[str, int]

