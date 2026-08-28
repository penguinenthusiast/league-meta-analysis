# How 26.16 changed NA ranked solo

An **insights briefing**, not a tracker. The question is what kind of ranked game people queue into, how that changed from late **26.15 → 26.16**, and whether that is what Riot said they wanted — in **low elo** (Bronze–Gold) and **high elo** (Emerald–Master+) separately. No blended “all ranks” headline.

Official notes say **26.x**. The API `gameVersion` says **16.x**. Same patches.

**Quote the ranges (Phase 5), not the point estimates (Phase 4).** Of 18 role-shape cells, **6** moves are clear.

---

## The finding

- **High-elo bot is the job that holds up.** Mage bot −4.8 pp [−6.7, −3.0], ADC +5.7 pp [+3.7, +7.7]. Leftover bot seats are not a clear move.
- **Low-elo bot is not a finding.** Both pieces include “no change.” Do not say Bronze–Gold moved off mages.
- **Jungle:** AP/tank **up** is clear in both bands. The AD fighter drop is not (high −2.2 pp just includes 0).
- **Roam is not a clean job.** Roam itself is not clear in either band. Low-elo lane support rose (+2.2 pp, clear). High-elo leftover supports rose (+2.4 pp, clear).
- **26.16 looks settled.** After a range, week 1 vs the rest of the patch is not a clear slide.
- **The two elos are still not the same lobby** on bot, roam, lane, and jungle fighter. Bot and lane gaps got closer.

Named-champ backup (pick, clear only): Camille support down and Camille top up in high elo; Nasus top up in both bands; Bel'Veth jungle down in low only. Spillover still worth naming: Talon jungle (high); Aurora / Viktor / Xerath mid; Ahri / Malzahar mid.

Study slice: **7,478** NA ranked solo games (queue 420). About 1,800–1,950 per band per analysis patch. Iron and Platinum out. 26.17 is a holdout — not analyzed.

---

## How to read this repo

1. This page — the finding.
2. [`NOTES.md`](NOTES.md) — words I kept needing, the phase diary, and the file map.
3. [`PROJECT_PLAN.md`](PROJECT_PLAN.md) — locked scope (why Platinum is out, why week 1 of 26.15 is out).
4. Notebooks, in order. They are pre-run. Shift+Enter is safe on 02–07 (they do not call Riot).

| Notebook | Phase | What it does |
|---|---|---|
| `01_phase0_prototype.ipynb` | 0 | Lab. One account, 20 games. Not the meta. |
| `02_phase1_collection.ipynb` | 1 | Did the sample match the plan? |
| `03_phase2_cleaning.ipynb` | 2 | Load CSVs into SQLite; integrity checks. |
| `04_phase3_map.ipynb` | 3 | Study slice + treatment arms from the *notes*, before rates. |
| `05_phase3_rates.ipynb` | 3 | Pick / win / ban with N. Role shape. Always split by band. |
| `06_phase4_jobs.ipynb` | 4 | Did each 26.16 job land, next to leftover seats? |
| `07_phase5_intervals.ipynb` | 5 | 95% ranges. What to quote. |

Start at **07** if you only want the scored briefing.

---

## What’s in git (and what is not)

**In the repo:** collector scripts (`collect/`), notebooks, patch-note tables (`data/reference/`), game-level `matches.csv` and `bans.csv`, and the briefing tables (`champion_role_rates.csv`, `job_scores.csv`, `shape_intervals.csv`, `job_intervals.csv`).

**Not in git** (I keep these on my machine):

- `.env` — the Riot key.
- `data/raw/` — 8,181 match JSON files and the seed list (PUUIDs).
- `data/processed/participants.csv` and `meta.sqlite` — player-level rows with PUUIDs. Rebuild SQLite with notebook 03 after a flatten.

This is personal analysis of the Riot API. Not affiliated with Riot Games.

---

## Setup

You do **not** need an API key to read the notebooks or the briefing tables.

```text
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

To collect or flatten locally: copy `.env.example` to `.env`, put a development key in `RIOT_API_KEY`, then from the repo root:

```text
python -m collect.seed_players
python -m collect.harvest_match_ids
python -m collect.fetch_matches
python -m collect.flatten
```

A development key dies every 24 hours (100 requests / 2 minutes). Do not commit `.env`.

---

## Status

Phases 0–5 are done. Next for me is Tableau (only charts that support the sentences above), then a one-page memo. No champion explorer. No 26.17 until its N matches 26.16.

The longer diary — including a glossary — is in [`NOTES.md`](NOTES.md).
