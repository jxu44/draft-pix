"""Central configuration: paths, constants, and environment variables."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Root paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[2]  # repo root
DATA_DIR = Path(os.getenv("DATA_DIR", ROOT / "data"))
MODELS_DIR = Path(os.getenv("MODELS_DIR", ROOT / "models"))

RAW_DIR = DATA_DIR / "raw"
INTERIM_DIR = DATA_DIR / "interim"
PROCESSED_DIR = DATA_DIR / "processed"
EVAL_DIR = PROCESSED_DIR / "eval"

# Ensure dirs exist at import time (safe for read-only raw)
for _d in (INTERIM_DIR, PROCESSED_DIR, EVAL_DIR, MODELS_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Processed file paths (single source of truth)
# ---------------------------------------------------------------------------
CHAMPIONS_PARQUET = PROCESSED_DIR / "champions.parquet"
PATCHES_PARQUET = PROCESSED_DIR / "patches.parquet"
MATCHES_PARQUET = PROCESSED_DIR / "matches.parquet"
PATCH_CHANGES_PARQUET = PROCESSED_DIR / "patch_changes.parquet"
COMMENTARY_PARQUET = PROCESSED_DIR / "commentary.parquet"
COMMENTARY_LINKS_PARQUET = PROCESSED_DIR / "commentary_match_links.parquet"

# ---------------------------------------------------------------------------
# League filter (major leagues only)
# ---------------------------------------------------------------------------
MAJOR_LEAGUES: frozenset[str] = frozenset(
    {
        "LCK",
        "LPL",
        "LEC",
        "LCS",
        "LTA N",
        "LTA S",
        "WLDs",
        "MSI",
        "KeSPA Cup",
        "EWC",
    }
)

# ---------------------------------------------------------------------------
# Draft constants
# ---------------------------------------------------------------------------
PICKS_PER_SIDE = 5
BANS_PER_SIDE = 5
MIN_GAME_LENGTH_SECONDS = 300

# ---------------------------------------------------------------------------
# Oracle's Elixir
# ---------------------------------------------------------------------------
ORACLE_ELIXIR_YEARS = list(range(2022, 2027))
ORACLE_ELIXIR_RAW_PATTERN = "oracles_elixir_{year}.csv"

# ---------------------------------------------------------------------------
# Data Dragon
# ---------------------------------------------------------------------------
DDRAGON_VERSIONS_URL = "https://ddragon.leagueoflegends.com/api/versions.json"
DDRAGON_CHAMPION_URL = (
    "https://ddragon.leagueoflegends.com/cdn/{version}/data/en_US/champion.json"
)

# ---------------------------------------------------------------------------
# Patch notes
# ---------------------------------------------------------------------------
PATCH_NOTES_RAW_DIR = RAW_DIR / "patch_notes"
PATCH_NOTES_URL_TEMPLATE = (
    "https://www.leagueoflegends.com/en-us/news/game-updates/patch-{patch_slug}-notes/"
)

# ---------------------------------------------------------------------------
# Reddit
# ---------------------------------------------------------------------------
REDDIT_RAW_DIR = RAW_DIR / "reddit" / "threads"
REDDIT_SUBREDDIT = "leagueoflegends"
REDDIT_POST_MATCH_PATTERN = "Post-Match Discussion"
REDDIT_TOP_COMMENTS = 200
REDDIT_RATE_LIMIT_PER_MIN = 60

# ---------------------------------------------------------------------------
# API keys (never hardcoded)
# ---------------------------------------------------------------------------
ANTHROPIC_API_KEY: str = os.environ.get("ANTHROPIC_API_KEY", "")
REDDIT_CLIENT_ID: str = os.environ.get("REDDIT_CLIENT_ID", "")
REDDIT_CLIENT_SECRET: str = os.environ.get("REDDIT_CLIENT_SECRET", "")
REDDIT_USER_AGENT: str = os.environ.get(
    "REDDIT_USER_AGENT", "lol-draft-retrieval/0.1"
)

# ---------------------------------------------------------------------------
# Model identifiers
# ---------------------------------------------------------------------------
CLAUDE_GENERATION_MODEL = "claude-sonnet-4-6"
CLAUDE_EXTRACTION_MODEL = "claude-haiku-4-5-20251001"
