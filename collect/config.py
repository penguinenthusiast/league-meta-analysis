"""Locked Phase 1 collection settings. Edit numbers here, not in scripts."""

from datetime import datetime, timezone

PLATFORM = "na1"
REGIONAL = "americas"
QUEUE_ID = 420  # ranked solo/duo
QUEUE_NAME = "RANKED_SOLO_5x5"

# Official notes are 26.x; match-v5 gameVersion is 16.x
PATCH_VERSION = {
    "26.15": "16.15",
    "26.16": "16.16",
    "26.17": "16.17",
}

# Inclusive start, exclusive end (UTC). 26.17 end is "now" at harvest time.
PATCH_WINDOWS = {
    "26.15": (
        datetime(2026, 8, 2, 18, 0, tzinfo=timezone.utc),
        datetime(2026, 8, 11, 18, 0, tzinfo=timezone.utc),
    ),
    "26.16": (
        datetime(2026, 8, 11, 18, 0, tzinfo=timezone.utc),
        datetime(2026, 8, 25, 18, 0, tzinfo=timezone.utc),
    ),
    "26.17": (
        datetime(2026, 8, 25, 18, 0, tzinfo=timezone.utc),
        None,
    ),
}

# Unique matches to keep per tier per patch. Bands sum to 2,000.
TIER_MATCH_TARGETS = {
    "BRONZE": 670,
    "SILVER": 670,
    "GOLD": 660,
    "EMERALD": 700,
    "DIAMOND": 700,
    "MASTER+": 600,
}

BAND_FOR_TIER = {
    "BRONZE": "low",
    "SILVER": "low",
    "GOLD": "low",
    "EMERALD": "high",
    "DIAMOND": "high",
    "MASTER+": "high",
}

DIVISION_TIERS = ("BRONZE", "SILVER", "GOLD", "EMERALD", "DIAMOND")
DIVISIONS = ("I", "II", "III", "IV")
APEX_TIERS = ("MASTER", "GRANDMASTER", "CHALLENGER")

SEED_PLAYERS_PER_DIVISION = 40
SEED_PLAYERS_APEX = {
    "MASTER": 100,
    "GRANDMASTER": 40,
    "CHALLENGER": 30,
}

# Development key: 20 req/s and 100 req / 2 min. Stay under the 2-minute cap.
MAX_REQUESTS_PER_2_MIN = 90
MIN_DURATION_SECONDS = 15 * 60

ANALYSIS_PATCHES = ("26.15", "26.16")
COLLECT_PATCHES = ("26.15", "26.16", "26.17")


def window_epoch(patch: str) -> tuple[int, int]:
    start, end = PATCH_WINDOWS[patch]
    start_ts = int(start.timestamp())
    end_ts = int((end or datetime.now(timezone.utc)).timestamp())
    return start_ts, end_ts


def apex_bucket(tier: str) -> str:
    return "MASTER+" if tier in APEX_TIERS else tier
