# anime-stream

A full-featured anime streaming web platform. The frontend (in `index.html`,
`css/`, and `js/`) provides catalog browsing, title detail pages, and a watch
view. This repository also ships a multi-language backend that handles the API,
recommendations, media transcoding, and edge caching.

## Architecture

```
Browser (HTML/CSS/JS)
      |
      v
FastAPI service  (python/api.py)  --- recommender (python/recommender.py)
      |
      v
Transcoder (go/transcoder)  ->  FFmpeg renditions
Edge CDN cache (rust/cdn)   ->  TTL-backed metadata cache
```

- **API layer** (Python / FastAPI): catalog, title detail, watch recording,
  and recommendation endpoints.
- **Recommender** (Python / numpy): item-item collaborative filtering with a
  lightweight alternating-least-squares matrix factorization for smoothing.
- **Transcoder** (Go): builds FFmpeg command lines for adaptive streaming
  renditions (360p to 1080p) and validates inputs.
- **Edge CDN** (Rust): an in-memory, TTL-aware cache for catalog and asset
  metadata at edge nodes.

## API

Run from the `python/` directory:

```
pip install -r requirements.txt
uvicorn api:app --reload
```

| Method | Path                 | Description                          |
|--------|----------------------|--------------------------------------|
| GET    | `/catalog`           | List the full catalog.               |
| GET    | `/anime/{id}`        | Title details plus related titles.   |
| POST   | `/watch/{id}`        | Record a watch event (body: user_id) |
| GET    | `/recommend/{user_id}` | Personalized recommendations.      |

Example:

```
curl http://localhost:8000/recommend/u1
```

## Recommender

The recommender reads `python/ratings.csv` (user, anime, rating). It builds a
rating matrix, factorizes it with ALS, and computes item-item cosine
similarity. Run it directly to print sample recommendations:

```
python recommender.py
```

## Transcoder

Build and run from `go/transcoder`:

```
go run . input.mkv ./out
go run . input.mkv ./out --run   # actually invoke ffmpeg
```

The default mode is a dry run that prints the FFmpeg command lines.

## Edge CDN cache

Build and run from `rust/cdn`:

```
cargo run
```

Implements `put`, `put_with_ttl`, and `get` with automatic expiry.

## License

MIT. See `LICENSE`.
