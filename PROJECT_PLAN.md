# League meta analysis — insights briefing

This is an **insights analytics** project, not a tracker site. Champion pick/win/ban is evidence. The finding is what game people queue into, how that game changed, and which way it is moving.

## North-star question

How is the ranked meta changing from **26.15 to 26.16** in low elo versus high elo — in what a game looks like, how concentrated each role is, and Riot’s stated targets — and is that direction intended, spillover, or still in motion?

Official patch notes are numbered **26.x**. The Riot API `gameVersion` is **16.x**. Prototype `16.16` = patch **26.16**.

## Locked scope

| Decision | Lock |
|---|---|
| Queue | Ranked solo/duo only (`queue=420`) |
| Region | NA1 |
| Low elo | Bronze, Silver, Gold (stratify so low is not just Gold) |
| High elo | Emerald, Diamond, Master+ (fold GM/Challenger into Master+) |
| Out | Iron, Platinum (Platinum is a buffer), flex/norms/ARAM |
| Core patches | 26.15 (baseline) → 26.16 (treatment) |
| 26.15 pre-period | Last 7–10 days only (season-open week is dirty) |
| 26.17 | Collect in parallel; analyze only when N matches 26.16 |
| Earlier patches | Out (26.14 is the previous ranked season) |
| Target N | 1,500–3,000 unique games **per band per patch**, equal N, not ladder-weighted |
| Match filters | Duration ≥ 15 minutes, no early surrender |

## Questions the briefing answers

1. What does a typical ranked game look like in each band this patch? (role shape)
2. How concentrated is each role? Is the meta narrowing or opening?
3. Where are presence, power, and fear out of line? (pick vs win vs ban)
4. From late 26.15 to 26.16, what actually moved?
5. Did 26.16’s stated job land in both populations? (less default roam; bot mages less dominant vs ADCs; jungle off Sundered Sky)
6. What moved that Riot did not name? (spillover)
7. Is the new meta settling, or still sliding? (week 1 vs rest of 26.16)
8. Are low and high elo the same game, and are they converging or drifting?

If a chart does not help one of these, it does not go in the portfolio.

## Treatment arms (code notes before outcomes)

For the 26.15 → 26.16 transition, every champion is one of:

- **Direct** — named in the 26.16 champion section
- **System-exposed** — not named, but in a targeted class (bot mage, roam support, Sundered Sky jungler, …)
- **Control** — neither

Split mixed/role-specific changes by role (e.g. Camille support vs top). Treat Bel'Veth 26.15 as structural, not a small nerf. Arena-only lines are not Summoner's Rift treatment.

Tables to fill first: `balance_changes`, `system_changes`.

## Direction metrics (required)

Champion arrows cannot say where the meta is going. Also compute:

- Role-shape rates (mage bot vs ADC bot, roam vs lane support, jungle class)
- Concentration (top-5 / top-10 pick share per role)
- Cross-elo pick-rank correlation
- Week-1 vs rest-of-patch slope

The product is a **one-page State of the meta memo**. Tableau supports the memo. The memo is the deliverable.

## Pipeline

1. Seed players from `league-exp-v4` (Bronze–Gold, Emerald–Diamond) and `league-v4` (Master+). Label each match `elo_band` from the **seeded** player.
2. Pull match IDs with `queue=420` and patch `startTime`/`endTime`. Dedupe. Save **raw JSON**, then flatten.
3. Schema: `matches`, `participants`, `bans`, `summoners`, `balance_changes`, `system_changes`. SQLite is enough.
4. Pick rate is games-with-champion / games, not participant-rows / 200. Always split by role and by band before pooling.
5. Stats: Wilson CIs, print N, sample floor per band, pre-specified treated set, `treated × post_patch × elo_band`.
6. Shrink noisy win rates (empirical Bayes) before you publish them.

## Machine learning

Not the application hook. Order: shrinkage and patch-effect regression first. Next-patch direction only after 4+ patches, with baseline “champions do not move,” last patch held out. Do **not** build draft-win predictors, recommenders, or a live meta-score site.

## Do not build

A u.gg clone, an all-champion explorer, a live updating site, ten rank-tier metas, or a blended “all ranks” headline. If you need one overall number, label it unweighted or ladder-weighted and say which.

## Current status (Phase 0–5 done)

Notebooks are named `NN_phaseK_topic.ipynb`. Phase 0 lab: `01_phase0_prototype.ipynb` (20 games, one account — a player biography, not a meta). Intervals: `07_phase5_intervals.ipynb`. Next is Phase 6 (Tableau). Quote only **clear** moves. Do not analyze 26.17.

## Phase 1 — collection

Executable locks live in `collect/config.py`. Do not collect from a single account. Seed players by rank, then take their ranked solo games in each patch window.

### How many unique matches

Aim for **2,000 unique games per band per patch** (middle of 1,500–3,000). Stratify by **tier**, not by the real ladder (that would be almost all Gold).

| Band | Tier | Unique matches / patch | Seed players (starting point) |
|---|---|---:|---:|
| Low | Bronze | 670 | 40 per division (160) |
| Low | Silver | 670 | 40 per division (160) |
| Low | Gold | 660 | 40 per division (160) |
| High | Emerald | 700 | 40 per division (160) |
| High | Diamond | 700 | 40 per division (160) |
| High | Master+ | 600 | ~100 Master, ~40 GM, ~30 Challenger |

Master+ overlap is high; take what is unique and top up Emerald/Diamond so the **band** still reaches ~2,000. Do not set a separate Challenger quota.

Two analysis patches × two bands ≈ **8,000** match-detail calls. 26.17 is extra and held out. A development key is 100 requests / 2 minutes (~2.5–4 hours of fetching, plus seeding). Checkpoint raw JSON so a dead key does not restart the pull.

### Time windows (UTC)

| Patch | Collect | Notes |
|---|---|---|
| 26.15 | 2026-08-02 18:00 → 2026-08-11 18:00 | Last 9 days only. Skip season-open week. |
| 26.16 | 2026-08-11 18:00 → 2026-08-25 18:00 | Full cycle. Treatment patch. |
| 26.17 | 2026-08-25 18:00 → now | Collect; do not analyze until N matches 26.16. |

API `gameVersion` prefixes: `16.15`, `16.16`, `16.17`. Filter by time **and** version after download.

### Order of work

1. Smoke test: a few Bronze players, a handful of matches, confirm `queueId == 420` and patch.
2. Seed all tiers → `data/raw/seeds/`.
3. Harvest match IDs in the windows → `data/raw/match_index.json`. First seed wins; drop IDs that appear in both bands.
4. Fetch match JSON → `data/raw/matches/{match_id}.json`. Skip files that already exist.
5. **In parallel, no API:** code `balance_changes` and `system_changes` for 26.15/26.16 from the notes before you look at outcomes.

Do not flatten into analysis tables until the smoke test passes and the notes tables exist.
