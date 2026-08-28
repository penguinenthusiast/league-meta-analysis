# League meta analysis — working notes

The public page is `README.md`. This file is the diary: words, phase-by-phase findings, and what each file is for.

This repo is an **insights briefing**, not a copy of u.gg. We are not ranking “who is OP.” We are asking what kind of ranked game people queue into, how that changed when patch **26.16** hit, and whether that is what Riot said they wanted — in **low elo** (Bronze–Gold) and **high elo** (Emerald–Master+) separately.

Official notes say **26.x**. The API `gameVersion` says **16.x**. Same patches. Prototype `16.16` = notes `26.16`.

---

## The question (north star)

How did the NA ranked solo meta change from late **26.15** to **26.16** in low vs high elo — in what a game looks like, how concentrated each role is, and Riot’s stated targets — and is that direction **intended**, **spillover**, or **still moving**?

Eight questions that come from that:

1. What does a typical game look like in each band? (ADC vs mage bot, roam vs lane support, jungle class)
2. How concentrated is each role? Narrowing or opening?
3. Where are presence, power, and fear out of line? (pick vs win vs ban)
4. What actually moved 26.15 → 26.16?
5. Did 26.16’s job land in both elos? (less default roam; mages less dominant vs ADCs; jungle off Sundered Sky)
6. What moved that Riot did not name?
7. Is 26.16 settling, or still sliding? (week 1 vs rest)
8. Are low and high elo the same game? Getting closer or further apart?

If a chart does not help one of these, it does not go in the portfolio.

---

## Words I keep needing

- **Seed** — a starting player we pick from a rank list. We are not studying that person. They are a door into that rank’s games.
- **PUUID** — Riot’s hidden player ID. We store this, not summoner names.
- **Tier / division** — Gold is a tier; I–IV are divisions (Gold I is higher than Gold IV). Master+ has no I–IV in the same way.
- **Elo band** — our two study groups. Low = Bronze, Silver, Gold. High = Emerald, Diamond, Master+ (GM and Challenger folded in). Iron out. Platinum out on purpose (a **buffer** so Gold and Emerald lobbies do not mix in the sample).
- **Queue 420** — ranked solo/duo only. Not Flex, norms, or ARAM.
- **Smoke test** — a tiny trial (5 Bronze IV players) to see if the API key works.
- **Harvest** — ask for lists of match IDs, not the full games yet.
- **Flatten** — unpack a messy JSON “backpack” into flat tables (rows and columns).
- **Treatment arm** — a label from the *notes*, not from the data: **direct** (named), **system-exposed** (in a class they aimed at), **control** (neither).
- **Study slice** — the games we may analyze: 26.15 (baseline) and 26.16 (treatment). 26.17 is a holdout.
- **Stated job** — what 26.16 said it wanted: less default roam; bot mages less dominant vs ADCs; jungle off Sundered Sky.
- **Expected direction** — buff, nerf, mixed, or **suppress** (make a class less dominant without naming champs).
- **Score this role** — a champ can get a system change everywhere (ADC base MR) but we only score the job in the lane the notes were about.
- **Freeze** — write the arm map down and stop editing it when rates appear. A surprising rate is a finding, not a reason to relabel.
- **Pick / win / ban** — presence, power, fear. Pick and ban divide by games in the cell. Win divides by games that champion played.
- **Sample floor** — we still compute tiny cells; we do not headline a champion rate with fewer than 30 games played.
- **Role shape** — among seats in a role (two bots per game), what class showed up: ADC vs mage, roam vs lane, AD fighter vs AP/tank.
- **Concentration** — share of a role held by the top 5 / top 10. Up = narrowing.
- **Delta** — 26.16 minus 26.15 in the *same* band. We never blend low and high.
- **Denominator** — what we divide by. Pick rate is games-with-champion ÷ games, not “rows in the participant file ÷ 200.”
- **Intended** — the class they aimed at moved the wanted way, **and** leftover seats in that role (`other`) did not move enough to explain it away.
- **Toward, but do not credit** — the class moved the right way, but `other` moved a lot too. We do not give the notes the win yet.
- **Spillover** — something we labeled **control** moved. Riot did not name it.
- **Week 1 vs rest** — first 7 days of 26.16 vs the days after. Sliding = the two halves look different (≥1.5 pp). Settling = they look the same.
- **Gap** — high-elo share minus low-elo share. Smaller than on 26.15 = the two elos got closer.
- **Range / CI** — a band that likely covers the true percent. Wider when N is small. We use 95%.
- **Wilson** — the formula for one percent (a pick rate or a role-shape share).
- **Newcombe** — two Wilson ranges turned into a range on the **difference** (26.16 minus 26.15, or week 1 vs rest).
- **Clear** — that difference range does **not** include 0. We can talk as if it moved.
- **Not clear** — the range includes 0. The point can still be +0.5 pp; we do not treat that as a finding.
- **Shrinkage** — pull a noisy champion win rate toward the role average so 12 games at 70% does not look like a fact.
- **Development key** — personal Riot API password. Dies every 24 hours. 100 requests / 2 minutes.

---

## What we have done so far

### Phase 0 — prototype (done)

`notebooks/01_phase0_prototype.ipynb` proved the API path: Riot ID → PUUID → match IDs → one match → a small table. We pulled **20 games from one account**. Maokai was in **16 of 20**. That is a player biography, not a meta. We kept the *pattern*, not the *sample*.

### Phase 1 — collection (done)

1. **Seeded 970 players** from league APIs (not from a friend list). 40 per Bronze–Diamond division; 100 Master, 40 GM, 30 Challenger. 0 duplicate PUUIDs.
2. **Harvested 9,396 unique match IDs** in the patch date windows. Same-band duplicate games skipped: 153 (mostly Master+). Cross-band drops: 0 (no game claimed by both low and high). API errors: 0. Bronze 26.15 ended **651 / 670** unique IDs — a little short.
3. **Downloaded 8,181 full games.** 1,215 IDs dropped (short game, remake, or client version ≠ the patch we stamped). 0 API errors. 26.15/26.16 have about **1,800–1,950 games per band**. 26.17 is a **holdout** (only 703 kept) — do not analyze it yet; ongoing patch.
4. **Flattened** into three CSVs. 8,181 matches, 81,810 participants (exactly 10 per game), 78,963 bans. 5 empty roles (Riot sometimes fails to assign a lane).
5. **Coded patch notes** into `data/reference/` from the official 26.15 and 26.16 pages *before* looking at pick/win. 26.16’s big story is systems (support quest, ADC MR, Sundered Sky, jungle pets), not a long list of named mage nerfs.

**26.15 dates:** last 9 days only (Aug 2–11 UTC). Week 1 was a ranked season reset — dirty baseline.

### Phase 2 — cleaning / SQLite (done)

`notebooks/03_phase2_cleaning.ipynb` loaded the CSVs into `data/processed/meta.sqlite` (a database that is one file on disk) and ran the integrity checklist in SQL. SQL is just `SELECT` / `FROM` / `WHERE` / `GROUP BY` — each check is a sentence we can rerun. **16 / 16 checks passed.** We flag bad rows. We do not drop off-meta picks or ugly KDA. We did not compute pick/win/ban yet.

What we found:

- Same grain as flatten: 8,181 matches, 81,810 participants, 78,963 bans. `patch` stored as **text** (`26.15`), not a float.
- No duplicate `match_id`. No orphan participant or ban rows.
- Every game is queue 420, ≥15 minutes, not an early surrender, 10 players, 5–5, exactly 5 wins.
- 5 empty `role` rows (Yorick, Teemo, Ashe, Neeko, Nautilus). Flagged and kept.
- Study N: 26.15 low 1,889 / high 1,947; 26.16 low 1,791 / high 1,851. 26.17 is still holdout (174 / 529).
- Mean bans 9.65 (empty slots were skipped). No zero-ban games.
- Notes: every named change has a direction and applies to SR. Mixed champs marked: Camille, Nasus, Poppy, Mordekaiser. All four 26.16 system-job rows are present.

### Phase 3 — EDA (done)

**Map first** (`04_phase3_map.ipynb`): study slice + frozen arms, **before** rates. **8 / 8 checks passed.**

- Study slice: **7,478** games. 26.15 low 1,889 / high 1,947; 26.16 low 1,791 / high 1,851. 26.17 (703) left out.
- **173** unique champions; **754** champion × role cells. Direct 26.16: Azir, Bel'Veth, Camille, Gwen, Kennen, Nasus, Poppy (split Camille / Nasus / Poppy by role). Arm cells: 31 direct, 224 system-exposed, 499 control.

**Rates second** (`05_phase3_rates.ipynb`): pick / win / ban with N, always split by band, joined to the frozen map. **8 / 8 checks passed.** No all-ranks headline. Sample floor for champion talk: **30 games played**.

What the numbers say (descriptive — Phase 4 scored the jobs):

- **Bot.** High elo moved toward ADCs (70.0% → **75.6%**) and off mages (23.9% → **19.0%**). Low elo was already ADC-heavy (83.4% → 83.9%); mage bot only slipped 12.4% → 11.5%.
- **Support.** Roam ticked down in both bands. Lane support **rose in low** (+2.2 pp) and **fell in high** (−1.3 pp). That job does not look like the same story in both elos.
- **Jungle.** AD fighter share down a little, AP/tank up a little, both bands. Same direction, small moves.
- **Concentration.** Bot and top got a bit narrower. Mid did not.
- **Direct (enough N).** Camille support pick fell in high elo (−4.7 pp); Camille top jumped (+6.3 pp). Nasus top jumped in both bands. Bel'Veth jungle pick fell. Do not read a win delta when one side is tiny (Nasus mid low had 5 games in 26.15).
- **Control.** Talon jungle, Ahri mid, and similar movers are the spillover pile — not a conclusion yet.

Rates file: `data/processed/champion_role_rates.csv` (2,387 rows). Pick = games with that champ in that role ÷ games in the cell.

### Phase 4 — did the job land? (done)

`notebooks/06_phase4_jobs.ipynb` scores the three 26.16 jobs **by band**, next to leftover seats in the same role. The scoreboard is role shape, not a champion win-rate list. Rules were written down before we read the table (flat under 0.5 pp; do not credit the notes if `other` moved 1.5 pp or more). **6 / 6 checks passed.** Phase 5 put ranges on these percents — several “intended” / “sliding” lines did not survive.

What the scores said (point estimates — Phase 5 is what we quote):

- **Bot mages vs ADCs: intended in both bands.** High is the real move (mage −4.8 pp, ADC +5.7 pp). Low was already ADC-heavy; both pieces ticked the wanted way and leftover bot seats barely moved.
- **Jungle off Sundered Sky: intended in both bands.** AD fighter down a little, AP/tank up a little. Leftover jungle seats stayed small. Same direction, not a flip.
- **Less default roam: not a clean job.** Low: roam barely moved (−0.5 pp), lane +2.2 pp — toward the notes, but leftover supports moved −1.7 pp, so **do not credit**. High: roam down (wanted) and lane also down (not wanted) → **mixed**. Other supports rose +2.4 pp. That job does not look like the same story in both elos.
- **Named champs (backup).** Camille support pick fell in high elo (−4.7 pp); Camille top jumped (+6.3 pp). Nasus top up both bands. Bel'Veth jungle down. These can agree with a job without *being* the job.
- **Spillover (question 6).** Biggest control pick moves sit in mid and jungle: Talon jungle (+3.6 pp high), Aurora / Viktor mid up in low, Ahri / Malzahar / Xerath mid down. We do not relabel them.
- **Week 1 vs rest (question 7).** High-elo bot is still sliding toward ADCs after week 1 (ADC +1.7 pp, mage −2.5 pp). Low-elo lane support is still sliding up (+2.1 pp). High jungle looks settled. Everything else is under the 1.5 pp cut. Games: week 1 ≈ 800 per band; rest ≈ 980–1,060.
- **Low vs high (question 8).** Bot and support gaps got **closer**. Jungle gaps got a bit **further apart**. They are still not the same lobby: high still has more mage bot and more roam than low.

Scores file: `data/processed/job_scores.csv` (6 rows: 3 jobs × 2 bands).

### Phase 5 — can we trust the size? (done)

`notebooks/07_phase5_intervals.ipynb` puts a **95% range** around the Phase 4 percents. One percent uses Wilson. A change (26.16 minus 26.15, or week 1 vs rest) uses Newcombe. **Clear** = the change range does not include 0. We do not edit Phase 4 labels; we add whether the move is clear. **7 / 7 checks passed.**

What the ranges say:

- **Bot mages vs ADCs.** High elo is the job we can stand on: mage −4.8 pp [−6.7, −3.0], ADC +5.7 pp [+3.7, +7.7]. Low elo was intended **on the point only** — both pieces include 0. Do not say low elo moved off mages.
- **Jungle off Sundered Sky.** AP/tank up is clear in both bands (low +2.6 [+0.8, +4.5]; high +2.0 [+0.2, +3.8]). The AD fighter drop is **not clear** (high −2.2 [−4.5, +0.0] just includes no change).
- **Less default roam.** Still not a clean job. The only clear support pieces are low-elo lane (+2.2 [+0.2, +4.2]) and high-elo leftover seats (+2.4 [+0.4, +4.4]). Roam itself is not clear in either band.
- **Named champs (pick).** Camille support −4.7 [−6.1, −3.3] high; Camille top +6.3 [+4.8, +7.8] high. Nasus top up both bands (clear). Bel'Veth jungle down is clear in **low** only. Azir and Gwen pick moves are not clear. Do not headline win deltas — Nasus mid low was 5 games in 26.15 (raw −66.7 pp, shrunk −29 pp).
- **Spillover (question 6).** Clear control pick moves we can still mention: Talon jungle +3.6 [+2.0, +5.3] high; Aurora mid +2.4 low; Malzahar / Ahri mid down in high; Viktor mid up and Xerath mid down in low. Veigar mid −1.9 includes 0 — drop it.
- **Week 1 vs rest (question 7).** After the range, **nothing is still sliding.** High-elo bot and low-elo lane looked like they were moving; those ranges include 0. Treat 26.16 as settled for the memo (week halves are smaller: ~800 / ~1,000 games).
- **Low vs high (question 8).** Bot ADC, bot mage, roam, lane, and jungle fighter gaps are still **real** on 26.16. Jungle AP/tank is not a real split. Bot and lane gaps got closer. They are still not the same lobby on bot and support.

Of 18 shape cells, **6** have a clear 15→16 move. Files: `data/processed/shape_intervals.csv`, `data/processed/job_intervals.csv`.

---

## Files (what they are for)

### Brain

| File | What it is |
|---|---|
| `PROJECT_PLAN.md` | Locked decisions. Why Platinum is out, why week 1 of 26.15 is out, the eight questions. |
| `README.md` | Public landing page — the finding a stranger reads first. |
| `NOTES.md` | These notes — what we did and what things mean. |
| `.cursor/rules/insights-project.mdc` | Local only (not in git). Reminder for a new chat so it does not become a tracker. |
| `.env` | `RIOT_API_KEY`. Never commit this. |
| `.env.example` | Blank template for the key. |
| `requirements.txt` | Python packages. |

### Factory (`collect/`) — scripts, not the notebook

| File | Job |
|---|---|
| `config.py` | Locked numbers: NA, queue 420, date windows, 40 per division. |
| `client.py` | Talks to Riot; waits so we do not get blocked; explains 401 (dead key). |
| `paths.py` | Where folders live. |
| `seed_players.py` | Who is in each rank. |
| `harvest_match_ids.py` | Which games those people played. |
| `fetch_matches.py` | The full game file. |
| `flatten.py` | Unpack JSON → three tables. |

### Data

| File | Contents | Purpose for the questions |
|---|---|---|
| `data/raw/seeds/players.json` | 970 doors (PUUID, tier, band) | Defines the two populations |
| `data/raw/seeds/smoke_bronze_iv.json` | 5-player test | History only |
| `data/raw/match_index.json` | 9,396 IDs + labels | Shopping list; first seed wins |
| `data/raw/matches/*.json` | 8,181 full games | Source of truth. Re-unpack later if we need items. |
| `data/processed/matches.csv` | 1 row per game | **Denominator.** Band, patch, start time (question 7–8) |
| `data/processed/participants.csv` | 10 rows per game (**has PUUID — not in git**) | What was played and who won (questions 1–4) |
| `data/processed/bans.csv` | Banned champs | Fear (question 3) |
| `data/processed/meta.sqlite` | Same five tables (**has PUUID — not in git**) | Rebuild locally with `03_phase2_cleaning.ipynb`. |
| `data/processed/champion_role_rates.csv` | Pick / win / ban + N + arm, one row per champ × role × patch × band | Evidence for questions 1–4. Not a leaderboard. |
| `data/processed/job_scores.csv` | One row per 26.16 job × band: direction + verdict + leftover-seat move | Questions 5–8. Role shape, not champ win rates. |
| `data/processed/shape_intervals.csv` | Role-shape percents with Wilson ranges and Newcombe deltas | What Tableau / the memo may quote. Clear vs not clear. |
| `data/processed/job_intervals.csv` | Phase 4 verdict plus whether each piece is clear | Question 5 after the range. |
| `data/processed/prototype_*.csv` | Old 20-game file | **Do not mix into the study** |
| `data/reference/balance_changes.csv` | Named champ changes | Direct treatment (questions 5–6) |
| `data/reference/system_changes.csv` | Items, quest, pets, ranked rules | System-exposed + 26.15 confounders |
| `data/reference/treatment_classes.csv` | Frozen class lists for the three 26.16 jobs | Who is system-exposed, and in which role |
| `data/reference/treatment_arms.csv` | One row per champion × role in the study | Join key for later rates. Frozen. |

### Notebooks

Named `NN_phaseK_topic.ipynb` so the file matches the phase.

| File | Role |
|---|---|
| `01_phase0_prototype.ipynb` | Phase 0 lab. API path works. Not the meta. |
| `02_phase1_collection.ipynb` | Phase 1 status check. Explains seeds → harvest → fetch → flatten → notes. Does not call Riot. Safe to Shift+Enter. |
| `03_phase2_cleaning.ipynb` | Phase 2. Builds `meta.sqlite` and runs the SQL checklist. Safe to Shift+Enter (rebuilds the file from CSVs). |
| `04_phase3_map.ipynb` | Phase 3 map. Study slice + treatment arms. Does not sort win rates. Safe to Shift+Enter (rewrites `treatment_arms.csv` from the frozen class lists). |
| `05_phase3_rates.ipynb` | Phase 3 rates. Pick/win/ban with N, role shape, concentration, 15→16 movement. Reads the frozen map; does not edit it. |
| `06_phase4_jobs.ipynb` | Phase 4. Scores the three 26.16 jobs × band vs leftover seats; week 1 vs rest; low–high gap. Does not edit the arm map. Safe to Shift+Enter. |
| `07_phase5_intervals.ipynb` | Phase 5. Wilson / Newcombe ranges on the Phase 4 percents; shrinkage on named win rates. Does not edit the arm map. Safe to Shift+Enter. |

---

## Technical skills used so far

- **Riot API** — Account/league vs match-v5, platform (`na1`) vs regional (`americas`), queue filter, time windows.
- **Sampling design** — Rank-seeded sample, equal N per band (not “whatever the ladder looks like”), Platinum buffer, no snowballing from the other 9 players in a lobby.
- **Rate limits and keys** — 100 asks / 2 minutes; checkpoint to disk so a dead key does not restart the pull.
- **Deduping** — Unique PUUID; unique `match_id`; drop a game if both bands claim it.
- **Data grain** — Match vs participant vs ban. Pick rate at the **game** grain.
- **ETL** — Extract (fetch JSON), transform (flatten, filters), load (CSVs; SQLite next).
- **Patch-notes coding** — Qualitative labels (buff/nerf/mixed/rework) *before* outcomes. That is analyst work, not scraping.
- **Python** — `requests`, `pandas`, scripts you can stop and resume (not one giant notebook dump).
- **Reproducibility** — `.env` for secrets, `config.py` for locks, raw JSON kept.
- **SQL / SQLite** — load CSVs into a file database; `SELECT` / `JOIN` / `GROUP BY` / `HAVING` as integrity checks; store `patch` as text; flag empty roles instead of dropping them.
- **Treatment-arm coding** — label every champion × role from the notes *before* outcomes. Direct vs system-exposed vs control. When notes name a class but not the champs, freeze an identity list and do not update it from pick rates.
- **Holdout** — keep 26.17 on disk, leave it out of the study slice.
- **Rate recipes** — pick and ban at the game grain; win at the champ-in-role grain; always print N; sample floor before headlining a cell.
- **Role-shape and concentration** — describe the lobby, not a champion rank list. Split by band before any “the meta moved” sentence.
- **Job scoring** — pre-specify “toward / mixed / against” and a control-seat rule *before* reading the table. Intended only if the class moved the wanted way *and* leftover seats stayed small. Split by band. Named champs are backup.
- **Within-patch slope** — week 1 vs rest of the same patch, same band. Sliding vs settling is a cut we wrote down (1.5 pp), not a vibe.
- **Cross-elo gap** — high minus low on the same shape, then ask if the gap shrank.
- **Wilson / Newcombe intervals** — a range on a percent, and a range on a change. Print N. Clear = the change range excludes 0.
- **Empirical-Bayes shrinkage** — pull a noisy win rate toward the role × band × patch mean before anyone would publish it.

Not yet: Tableau, a one-page memo, next-patch prediction. Shrinkage (Phase 5) is the first ML-shaped step; a treated × patch × band model waits until we want it, and next-patch ML waits for 4+ patches.

---

## What we are not doing

A live site, a champion search page, draft-win prediction, Iron, ten rank tiers, a blended “all ranks” headline, or analyzing 26.17 until its N looks like 26.16.
