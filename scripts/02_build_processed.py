"""
Phase 1: Build all processed Parquet files from raw sources.

Running this script is the single reproducible path from raw → processed.
It must be idempotent: running it twice produces the same outputs.

Steps:
    1. Build champions.parquet from Data Dragon
    2. Build patches.parquet from Oracle's Elixir + patch dates
    3. Build matches.parquet from Oracle's Elixir CSVs
    4. Build patch_changes.parquet via Claude extraction
    5. Build commentary.parquet + commentary_match_links.parquet

Usage:
    python scripts/02_build_processed.py [--step {champions,patches,matches,patch_changes,commentary}]
"""

from __future__ import annotations

# TODO: implement in Phase 1

if __name__ == "__main__":
    raise NotImplementedError("Phase 1: not yet implemented")
