"""
Phase 1, Task 10: Data quality test suite.

All tests here require the processed Parquet files to exist.
Run after `python scripts/02_build_processed.py`.
"""

from __future__ import annotations

import pytest
import pandas as pd
from pathlib import Path

from lol_draft.config import (
    CHAMPIONS_PARQUET,
    MATCHES_PARQUET,
    PATCHES_PARQUET,
    COMMENTARY_LINKS_PARQUET,
    PICKS_PER_SIDE,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def champions() -> pd.DataFrame:
    if not CHAMPIONS_PARQUET.exists():
        pytest.skip("champions.parquet not yet built")
    return pd.read_parquet(CHAMPIONS_PARQUET)


@pytest.fixture(scope="module")
def matches() -> pd.DataFrame:
    if not MATCHES_PARQUET.exists():
        pytest.skip("matches.parquet not yet built")
    return pd.read_parquet(MATCHES_PARQUET)


@pytest.fixture(scope="module")
def patches() -> pd.DataFrame:
    if not PATCHES_PARQUET.exists():
        pytest.skip("patches.parquet not yet built")
    return pd.read_parquet(PATCHES_PARQUET)


@pytest.fixture(scope="module")
def commentary_links() -> pd.DataFrame:
    if not COMMENTARY_LINKS_PARQUET.exists():
        pytest.skip("commentary_match_links.parquet not yet built")
    return pd.read_parquet(COMMENTARY_LINKS_PARQUET)


# ---------------------------------------------------------------------------
# Champion tests
# ---------------------------------------------------------------------------

def test_no_duplicate_champion_ids(champions):
    assert champions["champion_id"].is_unique, "Duplicate champion_ids in champions.parquet"


def test_no_duplicate_canonical_names(champions):
    assert champions["name_canonical"].is_unique, "Duplicate canonical names in champions.parquet"


def test_required_champion_columns(champions):
    required = {"champion_id", "name_canonical", "name_aliases", "primary_role",
                 "damage_type", "range_type", "class_tags"}
    assert required.issubset(champions.columns), f"Missing columns: {required - set(champions.columns)}"


# ---------------------------------------------------------------------------
# Match tests
# ---------------------------------------------------------------------------

def test_no_duplicate_match_ids(matches):
    assert matches["match_id"].is_unique, "Duplicate match_ids in matches.parquet"


def test_winner_values(matches):
    assert set(matches["winner"].unique()).issubset({"blue", "red"}), \
        "winner column has unexpected values"


def test_picks_per_side(matches):
    for side in ("blue", "red"):
        col = f"{side}_picks"
        bad = matches[matches[col].map(len) != PICKS_PER_SIDE]
        assert len(bad) == 0, f"{len(bad)} matches with wrong {side} pick count"


def test_no_missing_winner(matches):
    assert matches["winner"].notna().all(), "Some matches have null winner"


def test_all_patches_in_reference(matches, patches):
    match_patches = set(matches["patch"].dropna().unique())
    ref_patches = set(patches["patch"].unique())
    unknown = match_patches - ref_patches
    assert not unknown, f"Matches reference unknown patches: {unknown}"


def test_game_length_minimum(matches):
    assert (matches["game_length_seconds"] >= 300).all(), \
        "Some matches are shorter than 300 seconds (remakes should be filtered)"


# ---------------------------------------------------------------------------
# Commentary link tests
# ---------------------------------------------------------------------------

def test_commentary_link_rate(commentary_links, matches):
    total_threads = len(commentary_links["thread_id"].unique())
    linked = commentary_links[commentary_links["match_id"].notna()]
    linked_threads = len(linked["thread_id"].unique())
    rate = linked_threads / total_threads if total_threads > 0 else 0.0
    assert rate >= 0.70, f"Commentary link rate {rate:.1%} is below 70% threshold"
