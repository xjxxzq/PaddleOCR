# PaddleOCR FastAPI Service

Bootstrap FastAPI service prepared for OCR workloads using PaddleOCR. Includes Dockerfile and Render blueprint for easy deployment.

## Features

- FastAPI app with health check at `GET /healthz`
- Config via environment variables (pydantic-settings)
- Optional auth: API Key (header `X-API-KEY`) and/or Basic Auth
- Dockerfile with pre-downloaded PP-OCR models to reduce cold start
- Render blueprint (`render.yaml`) for one-click deploy

## Requirements

Python 3.10+

Key Python dependencies (see `requirements.txt`):
- `fastapi`, `uvicorn[standard]`
- `paddlepaddle-cpu`, `paddleocr` (CPU-only)
- `pdf2image`, `pillow`, `opencv-python-headless`
- `numpy`, `pandas`, `openpyxl`, `xlsxwriter`
- `boto3`, `python-multipart`, `pydantic-settings`

Note: CPU-only build is used (no GPU). Models are the lightweight PP-OCR defaults.

## Project Structure

```
app/
  core/config.py        # pydantic settings
  deps/auth.py          # API key + optional Basic Auth deps
  main.py               # FastAPI app
  services/             # (placeholder)
  static/               # static files
  templates/index.html  # placeholder index

requirements.txt
Dockerfile
render.yaml
README.md
```

## Configuration

Environment variables (placeholders provided in `render.yaml`):
- `API_KEYS`: Comma-separated list of API keys. Header: `X-API-KEY`.
- `BASIC_AUTH_USER` / `BASIC_AUTH_PASS`: Optional HTTP Basic credentials.
- `S3_BUCKET`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, `S3_ENDPOINT_URL`: S3 config.
- `PAGE_LIMIT`: Default page limit for processing (int).
- `FILE_SIZE_LIMIT_MB`: Max accepted file size in MB (int).

If neither API keys nor Basic Auth are set, endpoints guarded by `auth_guard` will allow requests.

## Local development

1. Create a virtualenv and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run the app

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open http://localhost:8000 to see the placeholder index. Health check: http://localhost:8000/healthz

> Note: `pdf2image` requires `poppler` installed locally (e.g., `apt-get install poppler-utils`).

## Docker

Build and run:

```bash
docker build -t paddleocr-service .
# First run may download models; subsequent runs are faster due to pre-download in image

# Run as non-root inside container, port 8000
docker run --rm -p 8000:8000 \
  -e API_KEYS="" \
  -e BASIC_AUTH_USER="" \
  -e BASIC_AUTH_PASS="" \
  paddleocr-service
```

Open http://localhost:8000/healthz

## Deploy to Render

1. Push this repo to GitHub
2. Click "New +" in Render and select "Blueprint"; point to `render.yaml` in your repo
3. Provide environment variables (see above)

Render will:
- Install requirements (`pip install -r requirements.txt`)
- Start the app: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- Health check endpoint: `/healthz`

## Notes on models and CPU-only

- The Dockerfile sets `PADDLEOCR_HOME=/opt/paddleocr` and triggers a tiny inference during build to pre-download default lightweight PP-OCR models. This minimizes cold start time in containers.
- CPU-only (`paddlepaddle-cpu`) is used to keep images and deployments lightweight.

## Testing

A minimal smoke test is provided for the health endpoint. Run:

```bash
pytest -q
```
