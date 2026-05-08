# CommArchive — Communication Log Processor

A Python-based backend system to **ingest, parse, and archive multi-channel communication logs** (email, SMS, chat, social, voice), mimicking enterprise compliance archiving workflows similar to platforms like Smarsh.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend Framework | FastAPI (Python) |
| Primary Database | MongoDB (via Motor async driver) |
| Search Engine | Elasticsearch |
| Containerization | Docker + Docker Compose |
| API Docs | Swagger UI (auto-generated) |

## Features

- **Multi-channel ingestion** — supports Email, SMS, Chat, Social, Voice logs
- **Full CRUD** — create, read, update, delete archived logs
- **Advanced filtering** — by channel, sender, recipient, keyword, date range
- **Full-text search** — Elasticsearch-powered with relevance scoring, fuzzy matching, and result highlighting
- **Dual storage** — MongoDB for flexible schema storage + Elasticsearch for fast search
- **Health check endpoint** — monitors connectivity to both databases
- **Sample data seeder** — populate the archive with realistic compliance-related logs

## Project Structure

```
CommArchive/
├── main.py                    # FastAPI app entry point
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── seed_data.py               # Sample data seeder
├── .env.example
└── app/
    ├── core/
    │   └── database.py        # MongoDB + Elasticsearch connections
    ├── models/
    │   └── log.py             # Pydantic schemas
    ├── routes/
    │   ├── logs.py            # CRUD endpoints
    │   ├── search.py          # Full-text search endpoint
    │   └── health.py          # Health check
    └── services/
        ├── log_service.py     # Core business logic
        └── search_service.py  # Elasticsearch query logic
```

## Getting Started

### Prerequisites
- Python 3.11+
- Docker & Docker Compose (recommended)
- MongoDB and Elasticsearch (or use Docker Compose)

### Option 1 — Docker Compose (Recommended)

```bash
# Clone the repo
git clone https://github.com/lalitha2410/CommArchive.git
cd CommArchive

# Start all services (API + MongoDB + Elasticsearch)
docker-compose up --build

# Seed sample data (in another terminal)
python seed_data.py
```

### Option 2 — Local Setup

```bash
# Clone and install dependencies
git clone https://github.com/lalitha2410/CommArchive.git
cd CommArchive
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your MongoDB and Elasticsearch URLs

# Run the API
uvicorn main:app --reload

# Seed sample data
python seed_data.py
```

## API Endpoints

Once running, visit **http://localhost:8000/docs** for the full interactive Swagger UI.

### Communication Logs

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/logs/` | Ingest a new communication log |
| `GET` | `/logs/` | List logs with filters (channel, sender, keyword, date) |
| `GET` | `/logs/{id}` | Get a single log by ID |
| `PATCH` | `/logs/{id}` | Update a log |
| `DELETE` | `/logs/{id}` | Delete a log |
| `GET` | `/search/?q=...` | Full-text search via Elasticsearch |
| `GET` | `/health` | Health check for MongoDB + Elasticsearch |

### Example: Ingest a log

```bash
curl -X POST http://localhost:8000/logs/ \
  -H "Content-Type: application/json" \
  -d '{
    "channel": "email",
    "sender": "alice@corp.com",
    "recipient": "compliance@corp.com",
    "subject": "Q3 Risk Report",
    "body": "Please find the Q3 risk assessment attached for regulatory review."
  }'
```

### Example: Full-text search

```bash
curl "http://localhost:8000/search/?q=compliance&channel=email"
```

### Example: Filter by channel and date

```bash
curl "http://localhost:8000/logs/?channel=chat&date_from=2025-01-01T00:00:00"
```

## How It Works

```
Incoming Communication Log
        ↓
   FastAPI Route
        ↓
  Log Service
   /        \
MongoDB    Elasticsearch
(store)     (index for search)
        ↓
  Archived & Searchable
```

1. A log is **ingested** via `POST /logs/`
2. It's stored in **MongoDB** with full metadata
3. It's simultaneously **indexed in Elasticsearch** for full-text search
4. Users can **filter** logs via MongoDB queries (exact match, date range)
5. Users can **search** logs via Elasticsearch (fuzzy, relevance-ranked)

## License

MIT
