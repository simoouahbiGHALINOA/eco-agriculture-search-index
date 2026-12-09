# eco-agriculture-search-index

A small, persistent Python search service for agricultural field and crop catalogs. It indexes field identifiers and names, crop and variety, region, soil type, season, and field notes for fast local discovery.

## Install and run

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m eco_agriculture_search_index
```

## Use the catalog

```python
from eco_agriculture_search_index import AgricultureField, AgricultureSearchIndex

catalog = AgricultureSearchIndex("fields.sqlite")
catalog.index_field(AgricultureField(
    field_id="FIELD-027",
    field_name="North Meadow",
    crop="winter wheat",
    region="East Anglia",
    soil_type="clay loam",
    season="winter",
    variety="Skyfall",
))
for hit in catalog.search("East Anglia wheat", filters={"season": "winter"}):
    print(hit.document["field_id"], hit.score)
```

`index_field` accepts an `AgricultureField` or mapping with the same fields. Re-indexing a field ID replaces its prior searchable record; `remove_field` deletes it. Search returns deterministic scored results and matched terms. Queries are case-insensitive, and optional exact field filters are case-insensitive.

## Ranking and storage

A local SQLite inverted index stores one posting per term, field, and catalog entry. BM25-style term frequency and inverse document frequency combine with field boosts (crop, field name, and ID rank above notes); contiguous phrase and whole-field matches receive additional boosts. Ties are ordered by field ID. No external service or runtime dependency is needed.

The original `EcoAgricultureSearchIndexStore` append/verify event API remains available for compatibility. See [architecture](docs/architecture.md) for the schema and boundaries.

## Tests

```powershell
python -m unittest discover -s tests -v
ruff check .
python -m compileall -q src tests
python -m pip wheel --no-deps --no-build-isolation . -w dist
```

## Scope

Designed for embedded/offline agricultural catalogs. Satellite ingestion, field-boundary GIS, crop-yield prediction, synchronization, and farm-management integrations are out of scope.
