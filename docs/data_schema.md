# Data Schema

Document every column of every processed table. Updated as Phase 1 progresses.

## champions.parquet

| Column | Type | Description |
|--------|------|-------------|
| `champion_id` | int | Stable Riot champion ID from Data Dragon |
| `name_canonical` | str | Single canonical name used everywhere in the codebase |
| `name_aliases` | list[str] | Every surface form seen in Oracle's Elixir data |
| `primary_role` | str | top / jng / mid / bot / sup |
| `damage_type` | str | AD / AP / mixed / true |
| `range_type` | str | melee / ranged |
| `class_tags` | list[str] | Riot class tags (e.g. Fighter, Mage, Tank, …) |

## patches.parquet

| Column | Type | Description |
|--------|------|-------------|
| `patch` | str | Normalized patch string, e.g. "14.5" |
| `release_date` | date | Official release date |
| `season` | int | Season number |
| `major_patch` | bool | True if .1 patch (e.g. 14.1) |
| `patch_notes_url` | str | URL to official patch notes page |

## matches.parquet

| Column | Type | Description |
|--------|------|-------------|
| `match_id` | str | Oracle's Elixir `gameid` |
| `date` | date | Match date |
| `patch` | str | Normalized patch string |
| `league` | str | League name (LCK, LPL, …) |
| `split` | str | Split name |
| `playoffs` | bool | True if playoff game |
| `blue_team` | str | Blue side team name |
| `red_team` | str | Red side team name |
| `blue_picks` | list[str] | Canonical champion names, pick order 1–5 |
| `red_picks` | list[str] | Canonical champion names, pick order 1–5 |
| `blue_bans` | list[str] | Canonical champion names (may include nulls) |
| `red_bans` | list[str] | Canonical champion names (may include nulls) |
| `blue_positions` | dict[str,str] | champion → position mapping |
| `red_positions` | dict[str,str] | champion → position mapping |
| `winner` | str | "blue" or "red" |
| `game_length_seconds` | int | Game duration |

## patch_changes.parquet

| Column | Type | Description |
|--------|------|-------------|
| `patch` | str | Normalized patch string |
| `target_type` | str | champion / item / system |
| `target_name` | str | Name of affected entity |
| `component` | str | Ability key (Q/W/E/R/P) or stat name |
| `direction` | str | buff / nerf / adjust / rework |
| `magnitude_text` | str | Raw text from patch notes |
| `magnitude_numeric` | float | Parsed numeric change (nullable) |
| `raw_text` | str | Original note text |

## commentary.parquet

| Column | Type | Description |
|--------|------|-------------|
| `doc_id` | str | Unique document identifier |
| `source` | str | reddit / youtube / article |
| `match_id` | str | Linked match (nullable) |
| `text` | str | Comment/post text |
| `timestamp` | datetime | Post time (UTC) |
| `score` | int | Upvotes or equivalent |
| `metadata` | str | JSON blob with source-specific fields |

## commentary_match_links.parquet

| Column | Type | Description |
|--------|------|-------------|
| `thread_id` | str | Reddit thread ID |
| `match_id` | str | Linked match_id (nullable) |
| `link_confidence` | str | exact / likely / ambiguous |
