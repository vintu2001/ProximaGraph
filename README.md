# ProximaGraph

A distributed social graph analysis and recommendation engine with full-text search. ProximaGraph ingests millions of synthetic user profiles and interaction edges, processes them through a machine learning pipeline, and serves intelligent recommendations and fast profile search via a REST API and interactive React dashboard.

---

## Overview

| Capability | Description |
|---|---|
| Graph Analysis | User relationships modelled as weighted edges in a distributed graph |
| Recommendations | ALS collaborative filtering re-ranked by XGBoost |
| Full-Text Search | Sub-50ms profile search powered by Elasticsearch |
| Semantic Enrichment | Gemini-powered bio embeddings for cold-start and semantic retrieval |
| API | FastAPI backend with `/search`, `/recommend`, `/graph` endpoints |
| UI | React + Tailwind dashboard with real-time search and force-directed network graph |

---

## Tech Stack

**Data & ML**
- Python 3.11, PySpark 3.5, XGBoost 2.x, scikit-learn
- ALS collaborative filtering, TF-IDF text features, K-Means clustering
- Faker + Pandas for synthetic data generation

**Search**
- Elasticsearch 8.x with a custom analyzer (stemming, synonyms, ASCII folding)

**Backend**
- FastAPI, uvicorn, pydantic-settings v2
- Redis for caching and rate limiting
- Google Gemini (`text-embedding-004`, `gemini-2.5-flash`) for optional enrichment

**Frontend**
- React 18, Vite, Tailwind CSS v3
- `react-force-graph-2d` (WebGL) for network visualization
- TanStack Query, Axios, Framer Motion, Recharts

**Infrastructure**
- Docker + Docker Compose

---

## Project Structure

```
proximagraph/
├── scripts/
│   ├── generate_data.py       # Phase 1: synthetic users + interactions
│   ├── spark_pipeline.py      # Phase 2: ALS + TF-IDF + K-Means
│   ├── train_xgboost.py       # Phase 3: XGBoost ranker training
│   └── index_to_es.py         # Phase 4: bulk index to Elasticsearch
├── backend/
│   ├── main.py                # FastAPI entry point
│   ├── config.py              # Pydantic settings with fail-fast validation
│   ├── dependencies.py        # Shared DI (ES client, Redis, model loader)
│   ├── search_service.py
│   ├── rec_service.py
│   ├── graph_service.py
│   ├── llm_service.py
│   ├── routers/
│   │   ├── search.py
│   │   ├── recommend.py
│   │   ├── graph.py
│   │   └── profile.py
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── components/        # SearchBar, ProfileCard, NetworkGraph, ...
│       ├── pages/             # Dashboard, UserProfile, Explore
│       ├── hooks/             # useSearch, useRecommendations, useGraph
│       └── api/client.js
├── data/                      # Generated data (gitignored)
├── models/                    # Saved model artifacts (gitignored)
├── docker-compose.yml
└── .env.example
```

---

## Getting Started

### Prerequisites

- Docker Desktop 4.x+
- Python 3.11+
- Node.js 20+
- Java 11+ (for Spark)

### 1. Configure environment

```bash
cp .env.example .env
```

Generate secrets and fill in the required values:

```bash
openssl rand -hex 32      # SECRET_KEY
openssl rand -hex 32      # JWT_SECRET_KEY
openssl rand -base64 24   # ELASTIC_PASSWORD
openssl rand -base64 24   # REDIS_PASSWORD
```

Add your Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey) as `GEMINI_API_KEY`.

### 2. Start infrastructure

```bash
docker-compose up -d elasticsearch redis
```

Wait for Elasticsearch to be ready:

```bash
curl -s http://localhost:9200/_cluster/health | python -m json.tool
```

### 3. Generate synthetic data

```bash
python scripts/generate_data.py --users 1000000 --seed 42
```

This produces `data/users.json` (1M profiles) and `data/interactions.csv` (~50M edges). Takes approximately 5–10 minutes.

### 4. Run the Spark pipeline

```bash
spark-submit --master local[*] scripts/spark_pipeline.py
```

Trains ALS embeddings and K-Means clusters, saves artifacts to `data/processed/` and `models/`. Approximately 15–30 minutes depending on hardware.

### 5. Train the XGBoost ranker

```bash
python scripts/train_xgboost.py
```

### 6. Index to Elasticsearch

```bash
python scripts/index_to_es.py
```

### 7. Start the backend

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 8. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173).

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service health check |
| `GET` | `/search?q=&size=10&from=0` | Full-text user search |
| `GET` | `/recommend/{user_id}?top_n=10` | XGBoost-ranked top-N recommendations |
| `GET` | `/graph/{user_id}?depth=1` | Social graph nodes and edges |
| `GET` | `/user-profile/{user_id}` | Full user profile |

### Example responses

**`GET /search?q=software engineer Berlin`**
```json
{
  "query": "software engineer Berlin",
  "total": 4821,
  "took_ms": 12,
  "results": [
    {
      "user_id": "...",
      "name": "Ada Müller",
      "bio": "...",
      "location": "Berlin, Germany",
      "interests": ["technology", "ai"],
      "score": 0.94
    }
  ]
}
```

**`GET /recommend/{user_id}`**
```json
{
  "user_id": "...",
  "recommendations": [
    {
      "user_id": "...",
      "name": "...",
      "similarity_score": 0.87,
      "als_score": 0.72,
      "content_score": 0.91,
      "cluster_match": true
    }
  ]
}
```

**`GET /graph/{user_id}`**
```json
{
  "nodes": [{ "id": "...", "name": "...", "group": 3 }],
  "links": [{ "source": "...", "target": "...", "weight": 0.8 }]
}
```

---

## ML Pipeline

### Recommendation

1. **ALS** — trains on the interaction graph to produce 50-dimensional user latent factor embeddings
2. **TF-IDF** — extracts bio and interest text features using Spark `HashingTF` + `IDF`
3. **K-Means** — clusters users into 20 groups based on text features
4. **XGBoost** — re-ranks candidates using six features: ALS cosine similarity, cluster match, interest overlap, follower count ratio, location match, and age delta

### Cold Start

For users with fewer than 10 interactions:

```
score = 0.3 × ALS_score + 0.7 × content_score
```

Content score uses TF-IDF cosine similarity against users in the same interest cluster. Weight shifts gradually toward ALS as interactions accumulate.

### Elasticsearch Custom Analyzer

The `proximagraph_analyzer` handles noisy free-text bios with:
- `lowercase` + `asciifolding` normalization
- `stop` word removal
- English stemmer
- Synonym expansion (`dev → developer → engineer`, `ai → machine learning`, etc.)

---

## Running the Full Stack with Docker

```bash
docker-compose up -d
```

Starts Elasticsearch, Redis, the FastAPI backend, and the Vite frontend dev server together.

Health checks:

```bash
curl http://localhost:9200/_cluster/health
curl http://localhost:8000/health
```

---

## Testing

```bash
# Backend unit tests
pytest backend/tests/ -v

# Backend integration tests (requires ES + Redis)
pytest backend/tests/integration/ -v --env=test

# Frontend unit tests
cd frontend && npm test

# Frontend E2E (requires full stack)
cd frontend && npm run test:e2e

# Validate generated data schema
python scripts/generate_data.py --users 1000 --seed 42 --validate
```
