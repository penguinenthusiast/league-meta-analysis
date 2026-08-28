"""Seed NA ranked solo players by tier. Run from the repo root:

    python -m collect.seed_players --smoke
    python -m collect.seed_players
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone

from collect.client import RiotClient
from collect.config import (
    APEX_TIERS,
    BAND_FOR_TIER,
    DIVISIONS,
    DIVISION_TIERS,
    SEED_PLAYERS_APEX,
    SEED_PLAYERS_PER_DIVISION,
    apex_bucket,
)
from collect.paths import SEEDS, ensure_raw_dirs


def _entry(row: dict, tier: str, division: str | None) -> dict | None:
    puuid = row.get("puuid")
    if not puuid:
        return None
    return {
        "puuid": puuid,
        "tier": tier,
        "division": division or row.get("rank"),
        "elo_band": BAND_FOR_TIER[apex_bucket(tier)],
        "league_points": row.get("leaguePoints"),
        "as_of": datetime.now(timezone.utc).isoformat(),
    }


def seed_division(client: RiotClient, tier: str, division: str, n: int) -> list[dict]:
    players = []
    seen = set()
    page = 1
    while len(players) < n and page <= 8:
        rows = client.league_exp_page(tier, division, page)
        if not rows:
            break
        for row in rows:
            item = _entry(row, tier, division)
            if item and item["puuid"] not in seen:
                seen.add(item["puuid"])
                players.append(item)
            if len(players) >= n:
                break
        page += 1
    return players


def seed_apex(client: RiotClient, tier: str, n: int) -> list[dict]:
    league = client.apex_league(tier)
    players = []
    seen = set()
    for row in league.get("entries", []):
        item = _entry(row, tier, row.get("rank"))
        if item and item["puuid"] not in seen:
            seen.add(item["puuid"])
            players.append(item)
        if len(players) >= n:
            break
    return players


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Seed 5 Bronze IV players only, to test the key and endpoint.",
    )
    args = parser.parse_args()
    ensure_raw_dirs()
    client = RiotClient()

    if args.smoke:
        players = seed_division(client, "BRONZE", "IV", 5)
        path = SEEDS / "smoke_bronze_iv.json"
        path.write_text(json.dumps(players, indent=2), encoding="utf-8")
        print(f"Wrote {len(players)} seeds to {path}")
        return

    all_seeds = []
    for tier in DIVISION_TIERS:
        for division in DIVISIONS:
            chunk = seed_division(client, tier, division, SEED_PLAYERS_PER_DIVISION)
            all_seeds.extend(chunk)
            print(f"{tier} {division}: {len(chunk)}")

    for tier in APEX_TIERS:
        chunk = seed_apex(client, tier, SEED_PLAYERS_APEX[tier])
        all_seeds.extend(chunk)
        print(f"{tier}: {len(chunk)}")

    unique = []
    seen_all = set()
    for row in all_seeds:
        if row["puuid"] in seen_all:
            continue
        seen_all.add(row["puuid"])
        unique.append(row)
    dropped = len(all_seeds) - len(unique)
    path = SEEDS / "players.json"
    path.write_text(json.dumps(unique, indent=2), encoding="utf-8")
    print(f"Wrote {len(unique)} seeds to {path} (dropped {dropped} duplicate PUUIDs)")


if __name__ == "__main__":
    main()
