# 🔗 LinkLytics

> A full-stack URL shortener with built-in click analytics. Shorten any link, share it, and watch the clicks roll in on a live time-series dashboard.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)

---

## ✨ Features

- **Instant shortening** — paste a long URL, get a clean base62 short code.
- **Fast redirects** — `GET /{code}` issues a `302` to the original URL.
- **Click tracking** — every visit records a timestamp, referrer, and user-agent.
- **Analytics dashboard** — per-link total clicks plus a clicks-over-time area chart (Recharts).
- **Zero setup** — SQLite via SQLAlchemy; tables auto-create on startup. No external database required.
- **Typed end-to-end** — Pydantic schemas on the backend, TypeScript on the frontend.

## 📸 Screenshot

> _Add a screenshot of the dashboard here, e.g. `docs/screenshot.png`._

```
[ screenshot placeholder ]
```

## 🏗️ Architecture

```
┌────────────────────┐        HTTP/JSON        ┌─────────────────────────┐
│  React + Vite (TS)  │  ───────────────────▶  │   FastAPI (Python)       │
│  - Shorten form     │                         │  - POST /api/shorten     │
│  - Links table      │  ◀───────────────────  │  - GET  /api/links       │
│  - Recharts chart   │                         │  - GET  /api/links/{c}/  │
└────────────────────┘                         │           stats          │
                                                │  - GET  /{code} → 302    │
                                                │           + record click │
                                                └───────────┬─────────────┘
                                                            │ SQLAlchemy
                                                            ▼
                                                   ┌──────────────────┐
                                                   │  SQLite (file)    │
                                                   │  links · clicks   │
                                                   └──────────────────┘
```

- **Redirect + click tracking:** when a short link is visited, the backend looks up the code, writes a `Click` row (timestamp, referrer, user-agent), and responds with a `302` to the original URL.
- **Analytics:** the stats endpoint groups clicks by day (`strftime`) to produce a time-series the frontend renders with Recharts.

## 🧰 Tech Stack

| Layer     | Technology                                   |
| --------- | -------------------------------------------- |
| Backend   | FastAPI, Uvicorn, SQLAlchemy 2.0, Pydantic 2 |
| Database  | SQLite (file-based, zero-config)             |
| Frontend  | React 18, Vite, TypeScript                   |
| Charts    | Recharts                                     |
| Testing   | pytest + FastAPI `TestClient`                |

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+

### 1. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Run the API (auto-creates the SQLite DB on first start)
uvicorn app.main:app --reload --port 8000
```

The API is now at <http://localhost:8000> and interactive docs at <http://localhost:8000/docs>.

Run the test suite:

```bash
python3 -m pytest
```

### 2. Frontend

```bash
cd frontend
npm install

# Optional: point the UI at a non-default API URL
cp .env.example .env.local        # edit VITE_API_BASE_URL if needed

npm run dev                       # dev server at http://localhost:5173
```

Production build:

```bash
npm run build
npm run preview
```

## 📚 API Reference

Base URL: `http://localhost:8000`

| Method | Endpoint                  | Description                                            | Request / Response                                                   |
| ------ | ------------------------- | ------------------------------------------------------ | -------------------------------------------------------------------- |
| `GET`  | `/api/health`             | Liveness probe                                         | → `{ "status": "ok" }`                                               |
| `POST` | `/api/shorten`            | Create a short code for a URL                          | `{ "url": "https://…" }` → `{ "code", "short_url", "original_url" }` |
| `GET`  | `/api/links`              | List all links with click counts (newest first)        | → `[{ "code", "original_url", "created_at", "clicks" }]`             |
| `GET`  | `/api/links/{code}/stats` | Click total + daily time-series for one link            | → `{ "code", "original_url", "total_clicks", "series": [...] }`      |
| `GET`  | `/{code}`                 | Redirect to the original URL and record a click         | → `302 Location: <original_url>`                                     |

### Example

```bash
# Shorten a URL
curl -X POST http://localhost:8000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/some/long/path"}'
# → {"code":"aZ3kPq1","short_url":"http://localhost:8000/aZ3kPq1","original_url":"https://example.com/some/long/path"}

# Visit the short link (records a click, then redirects)
curl -i http://localhost:8000/aZ3kPq1
```

## 📁 Project Structure

```
linklytics/
├── backend/
│   ├── app/
│   │   ├── main.py        # FastAPI app + routes
│   │   ├── database.py    # engine, session, Base
│   │   ├── models.py      # Link & Click ORM models
│   │   ├── schemas.py     # Pydantic request/response models
│   │   └── codes.py       # base62 code generator
│   ├── tests/             # pytest suite (TestClient + temp SQLite)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx        # dashboard UI
│   │   ├── api.ts         # typed API client
│   │   └── components/
│   │       └── ClicksChart.tsx
│   ├── index.html
│   └── package.json
└── README.md
```

## 📄 License

MIT — free to use, learn from, and build on.
