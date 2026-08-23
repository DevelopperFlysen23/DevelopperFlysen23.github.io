"""FastAPI backend for the anime streaming platform.

Serves the public catalog, individual anime details, records watch
events, and exposes content-based recommendations built on top of the
collaborative recommender.
"""

from __future__ import annotations

import time
from typing import Dict, List

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from recommender import Recommender, load_ratings

app = FastAPI(title="anime-stream API", version="1.0.0")

CATALOG: List[Dict] = [
    {
        "id": "a1",
        "title": "Hoshikaze Chronicles",
        "genre": ["action", "sci-fi"],
        "year": 2021,
        "episodes": 24,
        "studio": "Aozora Works",
        "synopsis": "A fleet of explorers navigates a dying star system.",
    },
    {
        "id": "a2",
        "title": "Sakura Lane",
        "genre": ["slice-of-life", "romance"],
        "year": 2019,
        "episodes": 12,
        "studio": "Momo Studio",
        "synopsis": "Two neighbors rediscover their hometown one spring.",
    },
    {
        "id": "a3",
        "title": "Iron Vanguard",
        "genre": ["mecha", "drama"],
        "year": 2022,
        "episodes": 36,
        "studio": "Kurogane Animation",
        "synopsis": "Pilots bond with sentient war machines.",
    },
    {
        "id": "a4",
        "title": "Night Market Tales",
        "genre": ["supernatural", "mystery"],
        "year": 2020,
        "episodes": 13,
        "studio": "Lantern Pictures",
        "synopsis": "A detective investigates spirits at a hidden market.",
    },
    {
        "id": "a5",
        "title": "Orbital Drift",
        "genre": ["sports", "sci-fi"],
        "year": 2023,
        "episodes": 25,
        "studio": "Aozora Works",
        "synopsis": "Racers compete in zero-gravity circuit leagues.",
    },
    {
        "id": "a6",
        "title": "Garden of Echoes",
        "genre": ["fantasy", "adventure"],
        "year": 2018,
        "episodes": 48,
        "studio": "Momo Studio",
        "synopsis": "A gardener uncovers a living labyrinth beneath the soil.",
    },
]

CATALOG_BY_ID: Dict[str, Dict] = {a["id"]: a for a in CATALOG}

RECOMMENDER = Recommender(load_ratings())

WATCH_LOG: List[Dict] = []


class WatchEvent(BaseModel):
    user_id: str
    position_seconds: int = 0


@app.get("/catalog")
def get_catalog() -> JSONResponse:
    return JSONResponse({"count": len(CATALOG), "items": CATALOG})


@app.get("/anime/{anime_id}")
def get_anime(anime_id: str) -> JSONResponse:
    item = CATALOG_BY_ID.get(anime_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Anime not found")
    related = [r[0] for r in RECOMMENDER.similar_items(anime_id, top_n=3)]
    return JSONResponse({"anime": item, "related": related})


@app.post("/watch/{anime_id}")
def record_watch(anime_id: str, event: WatchEvent) -> JSONResponse:
    if anime_id not in CATALOG_BY_ID:
        raise HTTPException(status_code=404, detail="Anime not found")
    entry = {
        "anime_id": anime_id,
        "user_id": event.user_id,
        "position_seconds": event.position_seconds,
        "timestamp": int(time.time()),
    }
    WATCH_LOG.append(entry)
    return JSONResponse({"status": "recorded", "event": entry})


@app.get("/recommend/{user_id}")
def recommend(user_id: str, top_n: int = 5) -> JSONResponse:
    items = RECOMMENDER.recommend_for_user(user_id, top_n=top_n)
    detailed = []
    for anime_id, score in items:
        anime = CATALOG_BY_ID.get(anime_id)
        if anime is not None:
            detailed.append({"anime": anime, "score": round(score, 4)})
    return JSONResponse({"user_id": user_id, "recommendations": detailed})


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
