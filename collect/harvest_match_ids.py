"""Collect unique ranked match IDs in each patch window until tier quotas fill.

    python -m collect.harvest_match_ids --smoke
    python -m collect.harvest_match_ids
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict

from collect.client import RiotClient
from collect.config import (
    COLLECT_PATCHES,
    TIER_MATCH_TARGETS,
    apex_bucket,
    window_epoch,
)
from collect.paths import MATCH_INDEX, SEEDS, ensure_raw_dirs


def _load_seeds(smoke: bool) -> list[dict]:
    path = SEEDS / ("smoke_bronze_iv.json" if smoke else "players.json")
    if not path.exists():
        raise FileNotFoundError(f"No seed file at {path}. Run seed_players first.")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    ensure_raw_dirs()

    seeds = _load_seeds(args.smoke)
    client = RiotClient()
    patches = ("26.16",) if args.smoke else COLLECT_PATCHES
    targets = {k: (5 if args.smoke else v) for k, v in TIER_MATCH_TARGETS.items()}

    counts: dict[tuple[str, str], int] = defaultdict(int)
    claimed: dict[str, dict] = {}
    same_band_dupes = 0
    cross_band_drops = 0
    api_errors = 0
    calls = 0

    if MATCH_INDEX.exists() and not args.smoke:
        claimed = {row["match_id"]: row for row in json.loads(MATCH_INDEX.read_text(encoding="utf-8"))}
        for row in claimed.values():
            counts[(row["patch"], row["tier_bucket"])] += 1
        print(f"Resuming with {len(claimed)} IDs already on disk.")

    def save() -> None:
        MATCH_INDEX.write_text(json.dumps(list(claimed.values()), indent=2), encoding="utf-8")

    for i, seed in enumerate(seeds, start=1):
        bucket = apex_bucket(seed["tier"])
        for patch in patches:
            if counts[(patch, bucket)] >= targets[bucket]:
                continue
            start_ts, end_ts = window_epoch(patch)
            try:
                ids = client.match_ids(seed["puuid"], start_ts, end_ts)
                calls += 1
            except Exception as exc:
                api_errors += 1
                print(f"API skip {seed['tier']} {patch}: {exc}")
                continue
            for match_id in ids:
                if match_id in claimed:
                    if claimed[match_id]["elo_band"] != seed["elo_band"]:
                        cross_band_drops += 1
                    else:
                        same_band_dupes += 1
                    continue
                claimed[match_id] = {
                    "match_id": match_id,
                    "patch": patch,
                    "tier_bucket": bucket,
                    "elo_band": seed["elo_band"],
                    "seed_puuid": seed["puuid"],
                    "seed_tier": seed["tier"],
                    "seed_division": seed.get("division"),
                }
                counts[(patch, bucket)] += 1
                if counts[(patch, bucket)] >= targets[bucket]:
                    break
        if i % 25 == 0 or i == len(seeds):
            save()
            print(
                f"seeds {i}/{len(seeds)} | unique games {len(claimed)} | "
                f"same-band dupes {same_band_dupes} | cross-band drops {cross_band_drops}"
            )

    save()
    print(f"Wrote {len(claimed)} unique match IDs to {MATCH_INDEX}")
    print(f"API calls: {calls} | errors: {api_errors}")
    print(f"Same-band duplicates skipped: {same_band_dupes}")
    print(f"Cross-band games dropped: {cross_band_drops}")
    for (patch, bucket), n in sorted(counts.items()):
        print(f"  {patch} {bucket}: {n} / {targets[bucket]}")


if __name__ == "__main__":
    main()
