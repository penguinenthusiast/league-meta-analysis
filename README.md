# League of Legends Meta Evolution Analysis

## Overview

This project explores how the League of Legends ranked champion meta
changes across patches using data collected from the Riot Games API.

**The project is currently in the prototype stage.**

## Research Goal

The long-term goal is to investigate changes in:

- Champion pick rate
- Champion win rate
- Champion popularity across patches
- Champion performance following buffs and nerfs
- Meta differences across ranked tiers and roles

## Current Prototype

The current prototype:

1. Converts a Riot ID into a PUUID.
2. Retrieves recent match IDs.
3. Downloads League match data.
4. Extracts participant-level statistics.
5. Creates a pandas DataFrame.
6. Calculates preliminary champion pick counts and win rates.
7. Identifies the game patch associated with each match.

The current sample is based on a small number of matches and is not
intended to represent the overall League of Legends meta.

## Planned Development

Future versions will include:

- Larger and more representative match samples
- Multiple ranked tiers
- Multiple League patches
- Duplicate match removal
- Patch-to-patch pick-rate and win-rate comparisons
- Riot patch-note integration
- SQL-based analysis
- Statistical analysis
- Tableau dashboard development

## Technologies

- Python
- pandas
- Riot Games API
- SQL
- Tableau
- Jupyter Notebook

## Disclaimer

This project is a personal educational and portfolio project and is
not endorsed by Riot Games.
