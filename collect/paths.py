from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
SEEDS = RAW / "seeds"
MATCHES = RAW / "matches"
MATCH_INDEX = RAW / "match_index.json"
MATCHES_TABLE = PROCESSED / "matches.csv"
PARTICIPANTS_TABLE = PROCESSED / "participants.csv"
BANS_TABLE = PROCESSED / "bans.csv"
SQLITE_DB = PROCESSED / "meta.sqlite"
REFERENCE = ROOT / "data" / "reference"
BALANCE_CHANGES = REFERENCE / "balance_changes.csv"
SYSTEM_CHANGES = REFERENCE / "system_changes.csv"
TREATMENT_CLASSES = REFERENCE / "treatment_classes.csv"
TREATMENT_ARMS = REFERENCE / "treatment_arms.csv"
RATES_TABLE = PROCESSED / "champion_role_rates.csv"
JOB_SCORES = PROCESSED / "job_scores.csv"
SHAPE_INTERVALS = PROCESSED / "shape_intervals.csv"
JOB_INTERVALS = PROCESSED / "job_intervals.csv"


def ensure_raw_dirs() -> None:
    SEEDS.mkdir(parents=True, exist_ok=True)
    MATCHES.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
