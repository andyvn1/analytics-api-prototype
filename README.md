# flask-analytics-service

A Flask REST API that ingests CSV files, preprocesses them with Pandas, and exposes analytical endpoints.

---

## Project structure

```
flask-analytics-service/
├── app/
│   ├── __init__.py          # App factory
│   ├── errors.py            # Consistent JSON error format
│   ├── preprocessing.py     # Pandas cleaning pipeline
│   ├── store.py             # In-memory dataset store
│   └── routes/
│       ├── __init__.py
│       ├── health.py        # GET /health
│       ├── ingest.py        # POST /ingest
│       └── datasets.py      # GET /datasets, /summary, /missing
├── tests/
│   ├── conftest.py
│   ├── test_health.py
│   └── test_ingest.py
├── wsgi.py
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

---

## Local setup

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the dev server
flask --app wsgi:app run --port 8000
```

---

## Running tests

```bash
pytest -v
```

---

## Docker

### Build and run

```bash
docker build -t flask-analytics-service .
docker run --rm -p 8000:8000 flask-analytics-service
```

### Docker Compose

```bash
docker compose up --build
```

The API will be available at `http://localhost:8000`.

---

## API reference & curl examples

### GET /health

```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

### POST /ingest

Upload a CSV file (multipart/form-data, field name `file`):

```bash
curl -X POST http://localhost:8000/ingest \
  -F "file=@data/sample.csv"
# {
#   "dataset_id": "3fa85f64-...",
#   "filename": "sample.csv",
#   "rows": 150,
#   "cols": 5,
#   "created_at": "2025-01-01T12:00:00+00:00"
# }
```

### GET /datasets

```bash
curl http://localhost:8000/datasets
# {"count": 1, "datasets": [...]}
```

### GET /datasets/\<dataset_id\>/summary

Returns descriptive statistics for numeric columns:

```bash
curl http://localhost:8000/datasets/3fa85f64-.../summary
# {
#   "dataset_id": "3fa85f64-...",
#   "rows": 150,
#   "cols": 5,
#   "numeric_summary": {
#     "age": {"count": 148.0, "mean": 32.5, "std": 9.1, "min": 18.0, "25%": 25.0, ...}
#   }
# }
```

### GET /datasets/\<dataset_id\>/missing

Returns missing-value counts and percentages per column:

```bash
curl http://localhost:8000/datasets/3fa85f64-.../missing
# {
#   "dataset_id": "3fa85f64-...",
#   "rows": 150,
#   "columns": [
#     {"column": "age", "missing_count": 2, "missing_pct": 1.33},
#     ...
#   ]
# }
```

---

## Error format

All errors return a consistent JSON body:

```json
{"error": "Human-readable description."}
```

Common status codes: `400` bad request, `404` not found, `413` file too large, `415` unsupported media type, `422` unprocessable CSV.
