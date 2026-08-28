"""Riot API client that respects a development key and writes nothing on failure."""

from __future__ import annotations

import os
import time

import requests
from dotenv import load_dotenv

from collect.config import MAX_REQUESTS_PER_2_MIN, PLATFORM, QUEUE_NAME, REGIONAL

load_dotenv()


class RiotClient:
    def __init__(self) -> None:
        key = os.getenv("RIOT_API_KEY")
        if not key:
            raise RuntimeError("RIOT_API_KEY is missing. Put it in a .env file at the repo root.")
        self.headers = {"X-Riot-Token": key}
        self._times: list[float] = []

    def get(self, url: str, params: dict | None = None) -> requests.Response:
        self._wait_for_slot()
        response = requests.get(url, headers=self.headers, params=params, timeout=30)
        self._times.append(time.monotonic())
        if response.status_code == 429:
            wait = int(response.headers.get("Retry-After", "10"))
            time.sleep(wait + 1)
            return self.get(url, params)
        if response.status_code == 401:
            raise RuntimeError(
                "Riot rejected the API key (401 Unauthorized). "
                "Development keys expire every 24 hours. "
                "Regenerate one at https://developer.riotgames.com and paste it into .env as RIOT_API_KEY."
            )
        return response

    def _wait_for_slot(self) -> None:
        now = time.monotonic()
        self._times = [t for t in self._times if now - t < 120]
        if len(self._times) >= MAX_REQUESTS_PER_2_MIN:
            sleep_for = 120 - (now - self._times[0]) + 0.25
            if sleep_for > 0:
                time.sleep(sleep_for)

    def league_exp_page(self, tier: str, division: str, page: int) -> list[dict]:
        url = (
            f"https://{PLATFORM}.api.riotgames.com/"
            f"lol/league-exp/v4/entries/{QUEUE_NAME}/{tier}/{division}"
        )
        response = self.get(url, params={"page": page})
        response.raise_for_status()
        return response.json()

    def apex_league(self, tier: str) -> dict:
        path = {
            "MASTER": "masterleagues",
            "GRANDMASTER": "grandmasterleagues",
            "CHALLENGER": "challengerleagues",
        }[tier]
        url = (
            f"https://{PLATFORM}.api.riotgames.com/"
            f"lol/league/v4/{path}/by-queue/{QUEUE_NAME}"
        )
        response = self.get(url)
        response.raise_for_status()
        return response.json()

    def match_ids(self, puuid: str, start_ts: int, end_ts: int, start: int = 0) -> list[str]:
        url = (
            f"https://{REGIONAL}.api.riotgames.com/"
            f"lol/match/v5/matches/by-puuid/{puuid}/ids"
        )
        response = self.get(
            url,
            params={
                "queue": 420,
                "startTime": start_ts,
                "endTime": end_ts,
                "start": start,
                "count": 100,
            },
        )
        response.raise_for_status()
        return response.json()

    def match(self, match_id: str) -> dict:
        url = (
            f"https://{REGIONAL}.api.riotgames.com/"
            f"lol/match/v5/matches/{match_id}"
        )
        response = self.get(url)
        response.raise_for_status()
        return response.json()
