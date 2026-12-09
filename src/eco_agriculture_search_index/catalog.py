"""Agricultural field and crop catalog search API."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass
from pathlib import Path

from .search import SearchResult, SQLiteInvertedIndex

_WEIGHTS = {
    "field_id": 4.0,
    "field_name": 2.8,
    "crop": 3.2,
    "variety": 2.2,
    "region": 1.8,
    "soil_type": 1.5,
    "season": 1.4,
    "notes": 0.7,
}


@dataclass(frozen=True)
class AgricultureField:
    field_id: str
    field_name: str
    crop: str
    region: str = ""
    soil_type: str = ""
    season: str = ""
    variety: str = ""
    notes: str = ""

    def __post_init__(self) -> None:
        for name in ("field_id", "field_name", "crop"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} must not be empty")


class AgricultureSearchIndex:
    """Index farm fields and their crop/catalog attributes."""

    def __init__(self, database: str | Path) -> None:
        self._index = SQLiteInvertedIndex(database, _WEIGHTS)

    def index_field(self, field: AgricultureField | Mapping[str, object]) -> None:
        record = field if isinstance(field, AgricultureField) else AgricultureField(**dict(field))
        self._index.index(record.field_id, asdict(record))

    def search(
        self,
        query: str,
        *,
        filters: Mapping[str, str] | None = None,
        limit: int = 10,
    ) -> list[SearchResult]:
        return self._index.search(query, filters=filters, limit=limit)

    def remove_field(self, field_id: str) -> bool:
        return self._index.remove(field_id)
