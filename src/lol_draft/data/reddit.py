"""
Collect post-match discussion threads from r/leagueoflegends.

Two collection paths:
  - PRAW:         recent threads (roughly last 1,000 results from search)
  - Arctic Shift: historical threads via public archive API

Each thread is saved as:
    data/raw/reddit/threads/{thread_id}.json

JSON schema per file:
    {
        "id":           str,
        "title":        str,
        "created_utc":  int,
        "score":        int,
        "url":          str,
        "selftext":     str,
        "comments": [
            {
                "id":          str,
                "body":        str,
                "score":       int,
                "created_utc": int,
                "author_hash": str   # sha256(author), never store raw username
            },
            ...
        ]
    }
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

from lol_draft.config import (
    REDDIT_CLIENT_ID,
    REDDIT_CLIENT_SECRET,
    REDDIT_USER_AGENT,
    REDDIT_RAW_DIR,
    REDDIT_POST_MATCH_PATTERN,
    REDDIT_SUBREDDIT,
    REDDIT_TOP_COMMENTS,
    REDDIT_RATE_LIMIT_PER_MIN,
)

# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _hash_author(author: str) -> str:
    """One-way hash of Reddit username for privacy."""
    return hashlib.sha256(author.encode()).hexdigest()[:16]


def _save_thread(thread_data: dict[str, Any], out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{thread_data['id']}.json"
    path.write_text(json.dumps(thread_data, ensure_ascii=False, indent=2))
    return path


def _thread_exists(thread_id: str, out_dir: Path) -> bool:
    return (out_dir / f"{thread_id}.json").exists()


# ---------------------------------------------------------------------------
# PRAW collection (recent ~1k posts)
# ---------------------------------------------------------------------------

def collect_via_praw(
    out_dir: Path | None = None,
    limit: int = 1000,
    skip_existing: bool = True,
) -> list[str]:
    """
    Search r/leagueoflegends for post-match threads using PRAW.

    Returns list of thread IDs saved.
    """
    try:
        import praw
    except ImportError:
        raise ImportError("Install praw: uv add praw")

    if not REDDIT_CLIENT_ID or not REDDIT_CLIENT_SECRET:
        raise ValueError(
            "REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET must be set in .env"
        )

    if out_dir is None:
        out_dir = REDDIT_RAW_DIR

    reddit = praw.Reddit(
        client_id=REDDIT_CLIENT_ID,
        client_secret=REDDIT_CLIENT_SECRET,
        user_agent=REDDIT_USER_AGENT,
    )

    subreddit = reddit.subreddit(REDDIT_SUBREDDIT)
    saved_ids: list[str] = []
    delay = 60.0 / REDDIT_RATE_LIMIT_PER_MIN  # seconds between requests

    results = subreddit.search(
        f'title:"{REDDIT_POST_MATCH_PATTERN}"',
        sort="new",
        limit=limit,
    )

    for submission in results:
        thread_id = submission.id

        if skip_existing and _thread_exists(thread_id, out_dir):
            continue

        # Fetch top comments (flat, sorted by best)
        submission.comment_sort = "best"
        submission.comments.replace_more(limit=0)  # don't fetch MoreComments
        comments = []
        for comment in submission.comments.list()[:REDDIT_TOP_COMMENTS]:
            comments.append(
                {
                    "id": comment.id,
                    "body": comment.body,
                    "score": comment.score,
                    "created_utc": int(comment.created_utc),
                    "author_hash": _hash_author(
                        str(comment.author) if comment.author else "[deleted]"
                    ),
                }
            )

        thread_data = {
            "id": thread_id,
            "title": submission.title,
            "created_utc": int(submission.created_utc),
            "score": submission.score,
            "url": submission.url,
            "selftext": submission.selftext,
            "comments": comments,
        }

        _save_thread(thread_data, out_dir)
        saved_ids.append(thread_id)
        time.sleep(delay)

    return saved_ids


# ---------------------------------------------------------------------------
# Arctic Shift collection (historical)
# ---------------------------------------------------------------------------

ARCTIC_SHIFT_SEARCH_URL = (
    "https://arctic-shift.quanticle.net/api/posts/search"
)
ARCTIC_SHIFT_COMMENTS_URL = (
    "https://arctic-shift.quanticle.net/api/comments/search"
)


def collect_via_arctic_shift(
    out_dir: Path | None = None,
    after_utc: int | None = None,
    before_utc: int | None = None,
    skip_existing: bool = True,
    batch_size: int = 100,
) -> list[str]:
    """
    Fetch post-match threads from the Arctic Shift public archive.

    Arctic Shift mirrors Pushshift data and does not require authentication.
    Rate-limit: be polite, add a short sleep between batches.

    Args:
        after_utc:  Unix timestamp lower bound (inclusive)
        before_utc: Unix timestamp upper bound (exclusive)
        batch_size: posts per API request (max 100)
    """
    try:
        import requests
    except ImportError:
        raise ImportError("Install requests: uv add requests")

    if out_dir is None:
        out_dir = REDDIT_RAW_DIR

    saved_ids: list[str] = []
    params: dict[str, Any] = {
        "subreddit": REDDIT_SUBREDDIT,
        "q": REDDIT_POST_MATCH_PATTERN,
        "limit": batch_size,
        "sort": "desc",
        "sort_type": "created_utc",
    }
    if after_utc:
        params["after"] = after_utc
    if before_utc:
        params["before"] = before_utc

    session = requests.Session()
    session.headers["User-Agent"] = REDDIT_USER_AGENT

    cursor_before = before_utc

    while True:
        if cursor_before is not None:
            params["before"] = cursor_before

        resp = session.get(ARCTIC_SHIFT_SEARCH_URL, params=params, timeout=30)
        resp.raise_for_status()
        posts = resp.json().get("data", [])

        if not posts:
            break

        for post in posts:
            thread_id = post.get("id", "")
            if not thread_id:
                continue

            if skip_existing and _thread_exists(thread_id, out_dir):
                continue

            # Fetch comments for this thread
            comments = _fetch_arctic_shift_comments(session, thread_id)

            thread_data = {
                "id": thread_id,
                "title": post.get("title", ""),
                "created_utc": int(post.get("created_utc", 0)),
                "score": int(post.get("score", 0)),
                "url": post.get("url", ""),
                "selftext": post.get("selftext", ""),
                "comments": comments,
            }

            _save_thread(thread_data, out_dir)
            saved_ids.append(thread_id)

        # Paginate: move before cursor to oldest post in this batch
        oldest = min(int(p.get("created_utc", 0)) for p in posts)
        if after_utc and oldest <= after_utc:
            break
        cursor_before = oldest - 1

        time.sleep(1.0)  # polite delay

    return saved_ids


def _fetch_arctic_shift_comments(
    session: Any,
    thread_id: str,
) -> list[dict[str, Any]]:
    """Fetch top comments for a single thread from Arctic Shift."""
    try:
        resp = session.get(
            ARCTIC_SHIFT_COMMENTS_URL,
            params={
                "link_id": f"t3_{thread_id}",
                "limit": REDDIT_TOP_COMMENTS,
                "sort": "desc",
                "sort_type": "score",
            },
            timeout=30,
        )
        resp.raise_for_status()
        raw_comments = resp.json().get("data", [])
    except Exception:
        return []

    comments = []
    for c in raw_comments:
        comments.append(
            {
                "id": c.get("id", ""),
                "body": c.get("body", ""),
                "score": int(c.get("score", 0)),
                "created_utc": int(c.get("created_utc", 0)),
                "author_hash": _hash_author(c.get("author", "[deleted]")),
            }
        )
    return comments


# ---------------------------------------------------------------------------
# Summary / inventory helpers
# ---------------------------------------------------------------------------

def list_collected_threads(out_dir: Path | None = None) -> list[str]:
    """Return thread IDs for all already-downloaded JSON files."""
    if out_dir is None:
        out_dir = REDDIT_RAW_DIR
    if not out_dir.exists():
        return []
    return [p.stem for p in out_dir.glob("*.json")]


def load_thread(thread_id: str, out_dir: Path | None = None) -> dict[str, Any]:
    if out_dir is None:
        out_dir = REDDIT_RAW_DIR
    path = out_dir / f"{thread_id}.json"
    return json.loads(path.read_text())
