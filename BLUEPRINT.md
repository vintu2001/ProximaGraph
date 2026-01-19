# ProximaGraph — Technical Blueprint & Implementation Guide

> **Distributed Social Graph Analysis · Recommendation Engine · Full-Text Search Platform**

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [System Architecture](#2-system-architecture)
3. [Tech Stack](#3-tech-stack)
4. [Directory Structure](#4-directory-structure)
5. [Environment & Secrets](#5-environment--secrets)
6. [Phase 1 — Synthetic Data Generation](#6-phase-1--synthetic-data-generation)
7. [Phase 2 — Spark Recommendation Pipeline](#7-phase-2--spark-recommendation-pipeline)
8. [Phase 3 — XGBoost Ranking Model](#8-phase-3--xgboost-ranking-model)
9. [Phase 4 — Elasticsearch Indexing](#9-phase-4--elasticsearch-indexing)
10. [Phase 5 — FastAPI Backend](#10-phase-5--fastapi-backend)
11. [Phase 6 — React Frontend & UI Design](#11-phase-6--react-frontend--ui-design)
12. [Phase 7 — Infrastructure & Docker](#12-phase-7--infrastructure--docker)
13. [Development Timeline](#13-development-timeline)
14. [Known Gotchas & Solutions](#14-known-gotchas--solutions)
15. [Testing Strategy](#15-testing-strategy)
16. [Running the Full Stack](#16-running-the-full-stack)

---

## 1. Project Overview

**ProximaGraph** is a distributed recommendation engine and search platform built around social graph analysis. It ingests millions of synthetic user profiles and interaction edges, processes them through a machine learning pipeline, and serves intelligent recommendations and fast full-text search via a modern REST API and interactive React dashboard.

### Core Capabilities

| Capability | Description |
|---|---|
| Graph Analysis | Model user relationships as weighted edges in a distributed graph |
| Recommendations | ALS collaborative filtering → XGBoost re-ranking pipeline |
| Full-Text Search | Sub-50ms profile search via Elasticsearch |
| Semantic Enrichment | Optional Gemini-powered embedding for cold-start and semantic retrieval |
| API | FastAPI backend with `/search`, `/recommend`, `/graph` endpoints |
| UI | React + Tailwind dashboard with real-time search and network graph |

---

## 2. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                            │
│   React + Tailwind Dashboard  ←→  react-force-graph (D3/WebGL)  │
└──────────────────────────────┬──────────────────────────────────┘
                               │ HTTP/REST
┌──────────────────────────────▼──────────────────────────────────┐
│                        FASTAPI BACKEND                          │
│   /search   /recommend/{id}   /graph/{id}   /user-profile/{id}  │
│   ┌──────────────┐   ┌─────────────────┐   ┌─────────────────┐ │
│   │ search_svc   │   │   rec_service   │   │  graph_service  │ │
│   │ (ES client)  │   │ (XGB + ALS pkl) │   │  (edge lookup)  │ │
│   └──────┬───────┘   └────────┬────────┘   └────────┬────────┘ │
└──────────┼────────────────────┼────────────────────┼───────────┘
           │                    │                     │
    ┌──────▼───────┐   ┌────────▼────────┐   ┌───────▼────────┐
    │Elasticsearch │   │  Redis Cache    │   │  Model Store   │
    │  (search +   │   │(rec results,    │   │ (als_model/    │
    │  embeddings) │   │ rate limiting)  │   │  xgb_model)    │
    └──────────────┘   └─────────────────┘   └────────────────┘
           ▲
           │ Bulk Index
┌──────────┴────────────────────────────────────────────────────┐
│                     SPARK PIPELINE                             │
│  interactions.csv → ALS → User Embeddings → K-Means Clusters  │
│  users.json → TF-IDF → Text Features → XGBoost Training       │
│                         ↓                                       │
│            Feature Vectors → ES Index + Model PKL              │
└───────────────────────────────────────────────────────────────┘
           ▲
           │ Generate
┌──────────┴────────────────────────────────────────────────────┐
│               SYNTHETIC DATA GENERATOR                         │
│           Faker + Pandas → users.json + interactions.csv       │
│                      1,000,000 users                           │
│                     50,000,000 edges                           │
└───────────────────────────────────────────────────────────────┘
```

---

## 3. Tech Stack

### Data & ML
| Component | Library/Tool | Version |
|---|---|---|
| Data Generation | `faker`, `pandas`, `numpy` | latest |
| Distributed Processing | Apache Spark / PySpark | 3.5.x |
| Collaborative Filtering | `pyspark.ml.recommendation.ALS` | Spark built-in |
| Text Features | Spark `HashingTF` + `IDF` | Spark built-in |
| Clustering | `pyspark.ml.clustering.KMeans` | Spark built-in |
| Ranking Model | `xgboost` (XGBClassifier) | 2.x |
| Scikit-Learn bridge | `scikit-learn` | 1.4.x |

### Search
| Component | Tool | Notes |
|---|---|---|
| Search engine | Elasticsearch | 8.x |
| ES Python client | `elasticsearch` (official) | 8.x |
| Bulk indexing | Spark-ES connector | `elasticsearch-spark-30` |

### Backend
| Component | Library | Notes |
|---|---|---|
| API Framework | FastAPI | 0.110+ |
| ASGI Server | uvicorn | with `--reload` in dev |
| Settings Management | `pydantic-settings` v2 | validates env on startup |
| Caching / Rate Limit | `redis` + `fastapi-limiter` | |
| Auth (optional) | `python-jose`, `passlib` | JWT HS256 |
| HTTP Client | `httpx` | async |

### LLM / Embeddings (optional)
| Component | Library | Notes |
|---|---|---|
| Gemini SDK | `google-generativeai` | API key required |
| Embedding model | `text-embedding-004` | 768-dim vectors |
| Text model | `gemini-2.5-flash` | reranking, query rewrite |

### Frontend
| Component | Library | Notes |
|---|---|---|
| Framework | React 18 | Vite build tooling |
| Styling | Tailwind CSS v3 | with `@tailwindcss/forms` |
| Graph Visualization | `react-force-graph-2d` | WebGL + D3 |
| Data Fetching | `@tanstack/react-query` | caching + deduplication |
| HTTP | `axios` | |
| Icons | `lucide-react` | |
| Animations | `framer-motion` | |
| Charts | `recharts` | similarity score charts |

### Infrastructure
| Component | Tool | Notes |
|---|---|---|
| Containerization | Docker + Docker Compose | |
| Elasticsearch | `docker.elastic.co/elasticsearch/elasticsearch:8.12.0` | |
| Redis | `redis:7-alpine` | |

---

## 4. Directory Structure

```
proximagraph/
├── .env                        # Real secrets — never commit
├── .env.example                # Placeholder template — safe to commit
├── .gitignore
├── BLUEPRINT.md                # This file
├── docker-compose.yml          # ES + Redis + Backend + Frontend
│
├── data/
│   ├── users.json              # Generated: 1M user profiles
│   ├── interactions.csv        # Generated: user-user edge weights
│   └── processed/
│       ├── user_features.parquet
│       └── als_embeddings.parquet
│
├── models/
│   ├── als_model/              # Saved PySpark ALS model
│   ├── xgb_model.json          # XGBoost booster save
│   └── kmeans_model/           # Saved KMeans model
│
├── scripts/
│   ├── generate_data.py        # Phase 1: create users.json + interactions.csv
│   ├── spark_pipeline.py       # Phase 2: ALS + TF-IDF + KMeans
│   ├── train_xgboost.py        # Phase 3: XGBClassifier training
│   └── index_to_es.py          # Phase 4: bulk index to Elasticsearch
│
├── backend/
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Pydantic settings, fail-fast validation
│   ├── dependencies.py         # Shared DI (ES client, Redis, model loader)
│   ├── routers/
│   │   ├── search.py           # GET /search?q=
│   │   ├── recommend.py        # GET /recommend/{user_id}
│   │   ├── graph.py            # GET /graph/{user_id}
│   │   └── profile.py          # GET /user-profile/{user_id}
│   ├── search_service.py       # Elasticsearch query logic
│   ├── rec_service.py          # XGBoost + ALS inference logic
│   ├── graph_service.py        # Edge lookup and graph serialization
│   ├── llm_service.py          # Gemini integration (optional enrichment)
│   └── requirements.txt
│
└── frontend/
    ├── index.html
    ├── vite.config.js
    ├── tailwind.config.js
    ├── package.json
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── api/
        │   └── client.js       # Axios instance + API helpers
        ├── components/
        │   ├── SearchBar.jsx   # Debounced full-text search input
        │   ├── ProfileCard.jsx # User card with similarity score badge
        │   ├── NetworkGraph.jsx# react-force-graph-2d visualization
        │   ├── RecommendList.jsx
        │   ├── Sidebar.jsx
        │   └── Navbar.jsx
        ├── pages/
        │   ├── Dashboard.jsx   # Main page
        │   ├── UserProfile.jsx # Deep-dive profile view
        │   └── Explore.jsx     # Graph explorer full-screen
        └── hooks/
            ├── useSearch.js
            ├── useRecommendations.js
            └── useGraph.js
```

---

## 5. Environment & Secrets

### Required Variables

```env
# App
APP_ENV=development
LOG_LEVEL=INFO

# FastAPI
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000
CORS_ORIGINS=http://localhost:5173

# Auth / Security
SECRET_KEY=<generated — openssl rand -hex 32>
JWT_SECRET_KEY=<generated — openssl rand -hex 32>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Elasticsearch
ELASTICSEARCH_URL=http://localhost:9200
ELASTICSEARCH_USERNAME=elastic
ELASTIC_PASSWORD=<generated — openssl rand -base64 24>
ELASTIC_INDEX_USERS=users
ELASTIC_VERIFY_CERTS=false

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_URL=redis://localhost:6379/0
REDIS_PASSWORD=<generated — openssl rand -base64 24>

# Gemini (optional but recommended)
LLM_PROVIDER=gemini
GEMINI_API_KEY=<from Google AI Studio>
GEMINI_TEXT_MODEL=gemini-2.5-flash
GEMINI_EMBEDDING_MODEL=text-embedding-004
```

### How to Get Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the key and paste it into `.env` as `GEMINI_API_KEY`

### Secret Generation Commands

```bash
# FastAPI security keys
openssl rand -hex 32      # → SECRET_KEY
openssl rand -hex 32      # → JWT_SECRET_KEY

# Service passwords
openssl rand -base64 24   # → ELASTIC_PASSWORD
openssl rand -base64 24   # → REDIS_PASSWORD
```

> **Security Rules:**
> - `.env` is gitignored — never commit it
> - Only commit `.env.example` with placeholder values
> - Rotate secrets every 60–90 days
> - In production: use GCP Secret Manager / AWS Secrets Manager

---

## 6. Phase 1 — Synthetic Data Generation

**Script:** `scripts/generate_data.py`

**Output:**
- `data/users.json` — 1,000,000 user records
- `data/interactions.csv` — ~50,000,000 weighted edges

**User Schema:**
```json
{
  "user_id": "uuid-v4",
  "name": "Faker.name()",
  "email": "Faker.email()",
  "bio": "2–4 sentence Faker text",
  "location": "City, Country",
  "interests": ["tag1", "tag2", "tag3"],
  "age": 18–65,
  "joined_at": "ISO-8601 datetime",
  "follower_count": 0–10000,
  "is_verified": true|false
}
```

**Interaction Schema:**
```
user_id_1, user_id_2, interaction_weight (0.1–1.0), interaction_type
```

**Interest Categories (for clustering):**
`technology`, `music`, `sports`, `art`, `gaming`, `travel`, `food`, `science`, `finance`, `fashion`

**Run:**
```bash
cd scripts
python generate_data.py --users 1000000 --seed 42
```

---

## 7. Phase 2 — Spark Recommendation Pipeline

**Script:** `scripts/spark_pipeline.py`

### Steps

1. **Load interactions.csv** into a Spark DataFrame
2. **ALS Training**
   - `maxIter=10`, `rank=50`, `regParam=0.1`
   - Produces user latent factor embeddings (50-dim vectors)
3. **Text Feature Engineering**
   - Load `users.json`, extract `bio` + `interests`
   - Apply `HashingTF` → `IDF` → TF-IDF feature vectors
4. **K-Means Clustering**
   - `k=20` clusters based on interests + text features
   - Labels used as a ranking signal
5. **Feature Export**
   - Save `als_embeddings.parquet` + `user_features.parquet`
   - Save model artifacts to `models/`

**Run:**
```bash
spark-submit --master local[*] scripts/spark_pipeline.py
```

### Cold Start Handling

For users with zero interactions (new users):
- Fall back to **content-based similarity**: cosine similarity of TF-IDF bio vectors
- Use **popularity prior**: recommend users with the highest follower counts in the same interest cluster
- As interactions accumulate: blend ALS score with content score using a configurable weight `α`

```
final_score = α × ALS_score + (1-α) × content_score
```

---

## 8. Phase 3 — XGBoost Ranking Model

**Script:** `scripts/train_xgboost.py`

### Input Features (per candidate pair)

| Feature | Source |
|---|---|
| ALS embedding cosine similarity | `als_embeddings.parquet` |
| K-Means cluster match (binary) | Spark KMeans output |
| Bio TF-IDF cosine similarity | text features |
| Location match (binary) | `users.json` |
| Follower count ratio | `users.json` |
| Interest overlap count | `users.json` |
| Age delta | `users.json` |

### Model

```python
XGBClassifier(
    objective='binary:logistic',
    n_estimators=300,
    max_depth=6,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    use_label_encoder=False,
    eval_metric='auc'
)
```

### Label Generation

Positive pairs: users who actually interacted (weight ≥ 0.5)  
Negative pairs: randomly sampled user pairs with no interaction

**Run:**
```bash
python scripts/train_xgboost.py
```

---

## 9. Phase 4 — Elasticsearch Indexing

**Script:** `scripts/index_to_es.py`

### Index Mapping

```json
{
  "mappings": {
    "properties": {
      "user_id":       { "type": "keyword" },
      "name":          { "type": "text", "analyzer": "proximagraph_analyzer" },
      "bio":           { "type": "text", "analyzer": "proximagraph_analyzer" },
      "location":      { "type": "keyword" },
      "interests":     { "type": "keyword" },
      "age":           { "type": "integer" },
      "follower_count":{ "type": "integer" },
      "is_verified":   { "type": "boolean" },
      "cluster_id":    { "type": "integer" },
      "embedding":     { "type": "dense_vector", "dims": 768 }
    }
  }
}
```

### Custom Analyzer (Noisy Bio Handling)

```json
{
  "settings": {
    "analysis": {
      "analyzer": {
        "proximagraph_analyzer": {
          "type": "custom",
          "tokenizer": "standard",
          "filter": [
            "lowercase",
            "asciifolding",
            "stop",
            "proximagraph_stemmer",
            "proximagraph_synonyms"
          ]
        }
      },
      "filter": {
        "proximagraph_stemmer": {
          "type": "stemmer",
          "language": "english"
        },
        "proximagraph_synonyms": {
          "type": "synonym",
          "synonyms": [
            "dev, developer, engineer",
            "ai, artificial intelligence, ml, machine learning",
            "js, javascript",
            "ux, ui, design, designer"
          ]
        }
      }
    }
  }
}
```

### Bulk Index

Uses the Spark-Elasticsearch connector to pipe the processed DataFrame directly:

```bash
python scripts/index_to_es.py
```

---

## 10. Phase 5 — FastAPI Backend

**Entry:** `backend/main.py`

### Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Service health check |
| `GET` | `/search?q={query}&size=10&from=0` | Full-text ES search |
| `GET` | `/recommend/{user_id}?top_n=10` | XGBoost-ranked top-N recommendations |
| `GET` | `/graph/{user_id}?depth=1` | Immediate social graph (nodes + edges) |
| `GET` | `/user-profile/{user_id}` | Full user profile with embedding metadata |

### Response Contracts

**`/search`**
```json
{
  "query": "software engineer Berlin",
  "total": 4821,
  "took_ms": 12,
  "results": [
    {
      "user_id": "...",
      "name": "...",
      "bio": "...",
      "location": "...",
      "interests": ["..."],
      "score": 0.94
    }
  ]
}
```

**`/recommend/{user_id}`**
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

**`/graph/{user_id}`**
```json
{
  "nodes": [
    { "id": "...", "name": "...", "group": 3 }
  ],
  "links": [
    { "source": "...", "target": "...", "weight": 0.8 }
  ]
}
```

### Config Validation (`backend/config.py`)

Uses `pydantic-settings` to validate all required secrets at startup — fails fast with clear error messages if any required variable is missing or empty.

---

## 11. Phase 6 — React Frontend & UI Design

### Design System

| Token | Value |
|---|---|
| Primary | `#6366F1` (indigo-500) |
| Secondary | `#0EA5E9` (sky-500) |
| Background | `#0F172A` (slate-900) — dark mode |
| Surface | `#1E293B` (slate-800) |
| Border | `#334155` (slate-700) |
| Text Primary | `#F1F5F9` (slate-100) |
| Text Muted | `#94A3B8` (slate-400) |
| Accent Success | `#22C55E` (green-500) |
| Accent Warning | `#EAB308` (yellow-500) |

### Pages

#### Dashboard (`/`)
- Full-width search bar at top with live debounce (300ms)
- Left sidebar: active filters (location, interest tags, verified badge)
- Main grid: `ProfileCard` components in responsive 3-column grid
- Right panel: selected user's graph preview (mini force-graph, 50 nodes max)

#### User Profile (`/profile/:id`)
- Hero banner with gradient background
- Avatar, name, verification badge, join date
- Bio block with keyword highlights
- Interests as colored pill tags
- Similarity score radial progress chart
- Recommended connections list below

#### Graph Explorer (`/explore`)
- Full-screen `react-force-graph-2d` canvas
- Node color = cluster group (20 colors)
- Node size = follower count (log scale)
- Edge opacity = interaction weight
- Click node → collapse sidebar shows profile + "Connect" CTA
- Controls: zoom, recenter, depth slider (1–3 hops), search-to-focus

### Components

**`SearchBar.jsx`**
- Debounced `useSearch` hook (300ms delay)
- Keyboard shortcut: `Cmd+K` to focus
- Animated underline on focus (Framer Motion)
- Loading spinner during fetch

**`ProfileCard.jsx`**
- Glassmorphism card with border glow on hover
- Similarity score as a color-coded percentage badge
- Interest tags as pills (max 3 visible, `+N more` overflow)
- "View Profile" and "Add Connection" action buttons

**`NetworkGraph.jsx`**
- Powered by `react-force-graph-2d`
- Maximum 300 nodes rendered at once (progressive loading beyond that)
- WebGL renderer for smooth 60fps
- Curved edges with directional arrows
- Node labels rendered at zoom level ≥ 0.8 only (de-clutters at distance)
- Minimap overlay in bottom-right corner

**Performance Optimizations for Graph**
- `useMemo` for node/link data to prevent unnecessary redraws
- Debounced window-resize handler
- `nodeCanvasObject` with `requestAnimationFrame` throttling
- Limit visible nodes per render: prioritize nodes with most connections
- Lazy-load depth-2 and depth-3 nodes on demand

---

## 12. Phase 7 — Infrastructure & Docker

### `docker-compose.yml` Services

| Service | Port | Notes |
|---|---|---|
| `elasticsearch` | 9200 | heap 2g, single node |
| `redis` | 6379 | `requirepass` set from env |
| `backend` | 8000 | mounts `./backend`, hot-reload |
| `frontend` | 5173 | Vite dev server |

### One-command startup

```bash
docker-compose up -d
```

### Health Checks

```bash
# Elasticsearch
curl http://localhost:9200/_cluster/health

# Redis
redis-cli -h localhost -p 6379 -a $REDIS_PASSWORD ping

# Backend
curl http://localhost:8000/health

# Frontend
open http://localhost:5173
```

---

## 13. Development Timeline

This section documents the **intended development history** of ProximaGraph from initial scaffolding through MVP completion.

### Milestone Breakdown

| # | Milestone | Target Date Range | Files Involved |
|---|---|---|---|
| 1 | Project init, directory structure, `.gitignore`, `.env.example` | Dec 25, 2025 | root config files |
| 2 | Synthetic data generator (`generate_data.py`) + sample output | Dec 28, 2025 | `scripts/generate_data.py`, `data/` |
| 3 | Spark ALS pipeline scaffold + `spark_pipeline.py` | Jan 2, 2026 | `scripts/spark_pipeline.py` |
| 4 | K-Means clustering + TF-IDF feature engineering | Jan 4, 2026 | `scripts/spark_pipeline.py` (update) |
| 5 | XGBoost training script + model save | Jan 7, 2026 | `scripts/train_xgboost.py`, `models/` |
| 6 | Elasticsearch index mapping + custom analyzer | Jan 9, 2026 | `scripts/index_to_es.py` |
| 7 | FastAPI app scaffold — health + config + DI | Jan 11, 2026 | `backend/main.py`, `backend/config.py`, `backend/dependencies.py` |
| 8 | Search and recommend service + routers | Jan 13, 2026 | `backend/search_service.py`, `backend/rec_service.py`, `backend/routers/` |
| 9 | Graph service + user profile router | Jan 15, 2026 | `backend/graph_service.py`, `backend/routers/graph.py` |
| 10 | Gemini LLM service integration (optional enrichment) | Jan 16, 2026 | `backend/llm_service.py` |
| 11 | React app scaffold + Tailwind config + routing | Jan 17, 2026 | `frontend/src/`, `frontend/tailwind.config.js` |
| 12 | SearchBar + ProfileCard + Dashboard page | Jan 18, 2026 | `frontend/src/components/`, `frontend/src/pages/Dashboard.jsx` |
| 13 | NetworkGraph component + Graph Explorer page | Jan 18, 2026 | `frontend/src/components/NetworkGraph.jsx` |
| 14 | Docker Compose — all services wired | Jan 18, 2026 | `docker-compose.yml` |

### Commit Message Convention

All commits use a concise single-line message, no description body:

```
git commit -m "init project"
git commit -m "data gen script working"
git commit -m "spark pipeline & ALS"
git commit -m "added kmeans clustering and tfidf features"
git commit -m "xgboost training"
git commit -m "adding custom analyzer for noisy bios"
git commit -m "config validation"
git commit -m "search and recommend endpoints"
git commit -m "graph endpoint and profile route added"
git commit -m "hooked up gemini for bio embeddings"
git commit -m "tailwind config and routing set up"
git commit -m "search bar and profile cards"
git commit -m "force graph working"
git commit -m "docker compose up"
```

---

## 14. Known Gotchas & Solutions

### Cold Start Problem (ALS)

**Problem:** New users have no interaction history, so ALS cannot generate embeddings.

**Solution:**
1. On first login, collect interests from onboarding flow
2. Compute TF-IDF bio similarity against existing users in the same interest cluster
3. Use popularity prior (top-N most-followed users in matching cluster)
4. Blend: `score = 0.3 × ALS + 0.7 × content` for users with < 10 interactions
5. Gradually shift weight toward ALS as interactions accumulate

### Noisy Bio Text in Elasticsearch

**Problem:** Free-text bios contain abbreviations, typos, mixed casing, URLs, and punctuation.

**Solution:** The `proximagraph_analyzer` defined in Phase 4:
- `lowercase` + `asciifolding` for normalization
- `standard` tokenizer (handles URL/email splitting)
- `stop` filter (removes noise words)
- Custom `stemmer` (english language)
- Custom `synonym` filter (maps common abbreviations)

### React Force Graph — 100+ Nodes Performance

**Problem:** Rendering hundreds of nodes in SVG or naive Canvas causes frame drops.

**Solution:**
- Use `react-force-graph-2d` with WebGL renderer (`enableNodeDrag`, `backgroundColor`)
- Cap visible nodes at 300; load depth-2 nodes lazily on click
- Use `useMemo` to prevent re-binding force simulation on every render
- Disable `nodeLabel` at zoom < 0.8 (too crowded to read anyway)
- Use `nodeCanvasObjectMode = 'replace'` for fully custom, lightweight renders
- Set `cooldownTicks=100` to stop simulation after stabilization (prevents idle CPU drain)

---

## 15. Testing Strategy

### Backend
```bash
# Unit tests
pytest backend/tests/ -v

# Integration test — requires ES + Redis running
pytest backend/tests/integration/ -v --env=test
```

### Frontend
```bash
cd frontend
npm test           # Vitest unit tests
npm run test:e2e   # Playwright E2E (requires backend + ES)
```

### Data Pipeline Validation
```bash
python scripts/generate_data.py --users 1000 --seed 42 --validate
# Checks: no nulls, ID uniqueness, weight range [0,1], schema compliance
```

---

## 16. Running the Full Stack

### Prerequisites

- Docker Desktop ≥ 4.x
- Python 3.11+
- Node.js 20+
- Java 11+ (for Spark)
- `GEMINI_API_KEY` in `.env` (for LLM features)

### Step-by-Step

```bash
# 1. Start infrastructure
docker-compose up -d elasticsearch redis

# 2. Wait for ES to be ready
curl -s http://localhost:9200/_cluster/health | python -m json.tool

# 3. Generate synthetic data (takes ~5–10 min for 1M users)
python scripts/generate_data.py --users 1000000 --seed 42

# 4. Run Spark pipeline (takes ~15–30 min depending on hardware)
spark-submit --master local[*] scripts/spark_pipeline.py

# 5. Train XGBoost ranker (~5 min)
python scripts/train_xgboost.py

# 6. Index to Elasticsearch (~10 min for 1M docs)
python scripts/index_to_es.py

# 7. Start backend
cd backend && uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 8. Start frontend
cd frontend && npm install && npm run dev

# Open browser
open http://localhost:5173
```

---

*ProximaGraph Blueprint — v1.0 — March 2026*
