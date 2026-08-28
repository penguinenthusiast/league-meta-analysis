"""Turn saved match JSON into three flat tables. No Riot calls.

    python -m collect.flatten
"""

from __future__ import annotations

import csv
import json

from collect.config import PATCH_VERSION
from collect.paths import (
    BANS_TABLE,
    MATCH_INDEX,
    MATCHES,
    MATCHES_TABLE,
    PARTICIPANTS_TABLE,
    ensure_raw_dirs,
)

VERSION_TO_PATCH = {version: patch for patch, version in PATCH_VERSION.items()}


def _patch_from_version(game_version: str) -> str | None:
    parts = str(game_version).split(".")
    if len(parts) < 2:
        return None
    return VERSION_TO_PATCH.get(".".join(parts[:2]))


def _load_index() -> dict[str, dict]:
    if not MATCH_INDEX.exists():
        raise FileNotFoundError(f"No match index at {MATCH_INDEX}.")
    rows = json.loads(MATCH_INDEX.read_text(encoding="utf-8"))
    return {row["match_id"]: row for row in rows}


def flatten_one(match: dict, index_row: dict, champ_names: dict[int, str]) -> tuple[dict, list[dict], list[dict]]:
    info = match["info"]
    match_id = index_row["match_id"]
    game_version = str(info.get("gameVersion", ""))
    match_row = {
        "match_id": match_id,
        "patch": _patch_from_version(game_version) or index_row["patch"],
        "game_version": game_version,
        "queue_id": info.get("queueId"),
        "game_duration": info.get("gameDuration"),
        "game_creation": info.get("gameCreation"),
        "early_surrender": bool(info.get("gameEndedInEarlySurrender")),
        "elo_band": index_row["elo_band"],
        "tier_bucket": index_row["tier_bucket"],
        "seed_tier": index_row["seed_tier"],
        "seed_division": index_row.get("seed_division"),
        "n_participants": len(info.get("participants", [])),
    }

    participants = []
    for person in info.get("participants", []):
        champ_id = person.get("championId")
        champ_name = person.get("championName")
        if champ_id and champ_name:
            champ_names[int(champ_id)] = champ_name
        participants.append(
            {
                "match_id": match_id,
                "puuid": person.get("puuid"),
                "champion_id": champ_id,
                "champion": champ_name,
                "role": person.get("teamPosition") or None,
                "team_id": person.get("teamId"),
                "win": bool(person.get("win")),
                "kills": person.get("kills"),
                "deaths": person.get("deaths"),
                "assists": person.get("assists"),
                "gold": person.get("goldEarned"),
                "cs_lane": person.get("totalMinionsKilled"),
                "cs_jungle": person.get("neutralMinionsKilled"),
            }
        )

    bans = []
    for team in info.get("teams", []):
        for ban in team.get("bans") or []:
            champ_id = ban.get("championId")
            if not champ_id or champ_id < 1:
                continue
            bans.append(
                {
                    "match_id": match_id,
                    "team_id": team.get("teamId"),
                    "champion_id": champ_id,
                    "champion": champ_names.get(int(champ_id)),
                    "pick_turn": ban.get("pickTurn"),
                }
            )
    return match_row, participants, bans


def main() -> None:
    ensure_raw_dirs()
    index = _load_index()
    files = sorted(MATCHES.glob("*.json"))
    champ_names: dict[int, str] = {}

    match_rows: list[dict] = []
    participant_rows: list[dict] = []
    ban_rows: list[dict] = []
    skipped_no_index = 0
    skipped_bad_shape = 0

    for i, path in enumerate(files, start=1):
        index_row = index.get(path.stem)
        if index_row is None:
            skipped_no_index += 1
            continue
        match = json.loads(path.read_text(encoding="utf-8"))
        people = match.get("info", {}).get("participants", [])
        if len(people) != 10:
            skipped_bad_shape += 1
            continue
        match_row, parts, bans = flatten_one(match, index_row, champ_names)
        match_rows.append(match_row)
        participant_rows.extend(parts)
        ban_rows.extend(bans)
        if i % 1000 == 0 or i == len(files):
            print(f"read {i}/{len(files)} files", flush=True)

    for row in ban_rows:
        if not row["champion"] and row["champion_id"] in champ_names:
            row["champion"] = champ_names[int(row["champion_id"])]

    _write_csv(MATCHES_TABLE, match_rows)
    _write_csv(PARTICIPANTS_TABLE, participant_rows)
    _write_csv(BANS_TABLE, ban_rows)

    print(f"matches: {len(match_rows)} -> {MATCHES_TABLE}")
    print(f"participants: {len(participant_rows)} -> {PARTICIPANTS_TABLE}")
    print(f"bans: {len(ban_rows)} -> {BANS_TABLE}")
    print(f"skipped (not in index): {skipped_no_index}")
    print(f"skipped (not 10 players): {skipped_bad_shape}")


def _write_csv(path, rows: list[dict]) -> None:
    if not rows:
        raise RuntimeError(f"No rows to write for {path}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
