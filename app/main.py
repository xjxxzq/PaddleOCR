from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="PaddleOCR Service", version="0.1.0")

_templates_dir = Path(__file__).parent / "templates"
_index_file = _templates_dir / "index.html"


@app.get("/", response_class=HTMLResponse)
async def index():
    if _index_file.exists():
        return HTMLResponse(_index_file.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>PaddleOCR Service</h1>")


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}
