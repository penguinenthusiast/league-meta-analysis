"""Download match JSON. Skips files that already exist.

    python -m collect.fetch_matches --smoke
    python -m collect.fetch_matches
"""

from __future__ import annotations

import argparse
import json

from collect.client import RiotClient
from collect.config import MIN_DURATION_SECONDS, PATCH_VERSION, QUEUE_ID
from collect.paths import MATCH_INDEX, MATCHES, ensure_raw_dirs


def _keep(match: dict, expected_patch: str) -> bool:
    info = match.get("info", {})
    if info.get("queueId") != QUEUE_ID:
        return False
    if info.get("gameDuration", 0) < MIN_DURATION_SECONDS:
        return False
    if info.get("gameEndedInEarlySurrender"):
        return False
    version = str(info.get("gameVersion", ""))
    prefix = PATCH_VERSION[expected_patch]
    return version.startswith(prefix)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true", help="Fetch at most 10 missing matches.")
    args = parser.parse_args()
    ensure_raw_dirs()

    if not MATCH_INDEX.exists():
        raise FileNotFoundError(f"No match index at {MATCH_INDEX}. Run harvest_match_ids first.")

    rows = json.loads(MATCH_INDEX.read_text(encoding="utf-8"))
    client = RiotClient()
    fetched = skipped = dropped = errors = 0
    total = len(rows)

    for i, row in enumerate(rows, start=1):
        dest = MATCHES / f"{row['match_id']}.json"
        if dest.exists():
            skipped += 1
            continue
        try:
            match = client.match(row["match_id"])
        except Exception as exc:
            errors += 1
            print(f"API skip {row['match_id']}: {exc}", flush=True)
            continue
        if not _keep(match, row["patch"]):
            dropped += 1
            continue
        dest.write_text(json.dumps(match), encoding="utf-8")
        fetched += 1
        if fetched == 1 or fetched % 25 == 0 or i == total:
            print(
                f"saved {fetched} | dropped {dropped} | errors {errors} | "
                f"already on disk {skipped} | index {i}/{total}",
                flush=True,
            )
        if args.smoke and fetched >= 10:
            break

    print(
        f"fetched={fetched} skipped_existing={skipped} "
        f"dropped_filter={dropped} errors={errors}",
        flush=True,
    )


if __name__ == "__main__":
    main()
