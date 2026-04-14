# LoL Draft Retrieval

A retrieval-augmented draft analysis system for professional League of Legends.

Given a partial or complete draft state, the system retrieves the most similar
historical pro matches and generates strategic analysis with verified citations.

> **Status:** Phase 1 in progress — data collection and infrastructure.

## What it does

- Accepts any partial or full draft state as input
- Returns the top-K most similar historical pro drafts
- Generates analyst-style commentary citing retrieved matches
- Evaluates win probability at each stage of the draft

## Tech stack

- **Embeddings:** custom contrastive champion + composition embeddings (PyTorch)
- **Retrieval:** FAISS (dense) + BM25 (sparse) + cross-encoder reranking
- **Temporal:** patch-aware reweighting via champion win-rate drift
- **Generation:** Claude (Anthropic API) with grounding verification
- **Storage:** DuckDB over Parquet files
- **Demo:** Streamlit

## Data sources

- [Oracle's Elixir](https://oracleselixir.com/) — professional match/draft data (2022–present)
- [Riot Data Dragon](https://developer.riotgames.com/docs/lol) — champion reference data
- Official LoL patch notes
- Reddit r/leagueoflegends post-match discussion threads

See [docs/data_schema.md](docs/data_schema.md) for full schema documentation.

## Setup

```bash
# Install uv (if not already installed)
pip install uv

# Install dependencies
uv sync --extra dev

# Copy and fill in environment variables
cp .env.example .env
# Edit .env with your ANTHROPIC_API_KEY and REDDIT_* credentials

# Download raw data and build processed files
make data
```

## Reproducing results

```bash
make all   # data → embeddings → index → evaluate
```

All steps are fully reproducible from raw sources. `data/raw/` is never modified.

## Progress

See [docs/PROGRESS.md](docs/PROGRESS.md) for current phase and task status.

## Results

*To be filled in after Phases 3–5 are complete.*

- Retrieval NDCG@10: TBD
- Retrieval Recall@10: TBD
- Full-draft Brier score: TBD

## License

MIT
