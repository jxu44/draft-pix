# Project Progress

## Current phase: Phase 1 — Data collection and infrastructure

### Phase 1 task checklist

- [x] **1.1** Project skeleton (pyproject.toml, directory structure, ruff/black/pytest config)
- [ ] **1.2** Oracle's Elixir ingestion (download CSVs 2022–2026)
- [ ] **1.3** Champion canonical reference (champions.parquet)
- [ ] **1.4** Patch canonical reference (patches.parquet)
- [ ] **1.5** Match-level records (matches.parquet)
- [ ] **1.6** Patch notes scraping + Claude extraction (patch_changes.parquet)
- [ ] **1.7** Reddit post-match thread collection
- [ ] **1.8** Commentary-to-match linking (commentary_match_links.parquet)
- [ ] **1.9** Commentary processed table (commentary.parquet)
- [ ] **1.10** Data quality test suite (pytest tests/test_data.py all pass)

### Phase 1 DoD
- [ ] All processed Parquet files exist and pass validation tests
- [ ] `scripts/02_build_processed.py` regenerates everything from raw
- [ ] README documents data sources and known limitations
- [ ] `docs/data_schema.md` describes every column of every processed table

---

## Upcoming phases

- Phase 2: Champion and composition embeddings
- Phase 3: Retrieval system
- Phase 4: RAG generation
- Phase 5: Predictive evaluation
- Phase 6: Demo and writeup
