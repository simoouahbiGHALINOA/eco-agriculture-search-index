# Architecture

## Domain model

`AgricultureField` captures the searchable catalog attributes: stable field ID, display name, crop, variety, region, soil type, season, and notes. Field ID, display name, and crop are required. Indexing the same field ID updates that catalog record.

## Index and ranking

`AgricultureSearchIndex` adapts each field to `SQLiteInvertedIndex`. SQLite stores canonical JSON documents, per-field token postings, and field lengths. Postings are indexed by term and document. Search gathers candidate fields, applies optional exact filters, and calculates BM25-style relevance with inverse document frequency and length normalization. Crop, field name, and ID have higher weights than free-text notes. Contiguous query phrases and exact whole-field matches boost scores. Results sort by descending score and then field ID.

Search is local and synchronous; empty or punctuation-only queries return no results. `remove_field` deletes the catalog entry and postings through foreign-key cascades. The legacy digest-linked `EcoAgricultureSearchIndexStore` remains available for compatibility and is separate from the searchable catalog.

## Boundaries

The database is an application-owned local SQLite file. Distributed synchronization, remote farm-management integrations, GIS/polygon search, satellite ingestion, access control, and cloud services are not included. `docs/index.html` is a static project overview; the Pages workflow publishes `docs/` from `main`.
