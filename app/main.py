import io
import os
from typing import Any, Dict, List, Optional

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import JSONResponse
from PIL import Image, UnidentifiedImageError

from .auth import require_api_key
from .config import MAX_IMAGE_SIZE_MB, MAX_IMAGES_PER_REQUEST
from .ocr import normalize_lang, run_ocr_on_image, get_engine

app = FastAPI(title="OCR API", version="1.0.0")


@app.on_event("startup")
def startup_init_default_engine():
    # Pre-initialize a default engine to speed up first request if not in mock mode
    try:
        get_engine(lang="ch_en", det=True, rec=True, rotate=False, ocr_version="PP-OCRv3")
    except Exception:
        # Ignore if environment cannot load PaddleOCR (tests may use mock)
        pass


@app.post("/ocr/image")
async def ocr_image(
    images: List[UploadFile] = File(..., description="One or more image files"),
    lang: str = Form(None),
    return_visual: Optional[bool] = Form(False),
    rotate: Optional[bool] = Form(False),
    det: Optional[bool] = Form(True),
    rec: Optional[bool] = Form(True),
    ocr_version: Optional[str] = Form("PP-OCRv3"),
    # Also allow params via query
    q_lang: Optional[str] = Query(None, alias="lang"),
    q_return_visual: Optional[bool] = Query(None, alias="return_visual"),
    q_rotate: Optional[bool] = Query(None, alias="rotate"),
    q_det: Optional[bool] = Query(None, alias="det"),
    q_rec: Optional[bool] = Query(None, alias="rec"),
    q_ocr_version: Optional[str] = Query(None, alias="ocr_version"),
    api_key: str = Depends(require_api_key),
):
    # Merge form and query params (query overrides form if provided)
    lang = q_lang if q_lang is not None else lang
    return_visual = q_return_visual if q_return_visual is not None else return_visual
    rotate = q_rotate if q_rotate is not None else rotate
    det = q_det if q_det is not None else det
    rec = q_rec if q_rec is not None else rec
    ocr_version = q_ocr_version if q_ocr_version is not None else ocr_version

    lang = normalize_lang(lang or "ch_en")
    return_visual = bool(return_visual)
    rotate = bool(rotate)
    det = bool(det)
    rec = bool(rec)
    ocr_version = ocr_version or "PP-OCRv3"

    if not images or len(images) == 0:
        raise HTTPException(status_code=400, detail="No images uploaded")

    if len(images) > MAX_IMAGES_PER_REQUEST:
        raise HTTPException(status_code=400, detail=f"Too many images. Max {MAX_IMAGES_PER_REQUEST} per request")

    # Validate and process each image
    results: List[Dict[str, Any]] = []
    for file in images:
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail=f"Unsupported content-type for {file.filename}")

        # Read content and enforce size limit
        content = await file.read()
        max_bytes = MAX_IMAGE_SIZE_MB * 1024 * 1024
        if len(content) > max_bytes:
            raise HTTPException(
                status_code=400,
                detail=f"File {file.filename} exceeds size limit of {MAX_IMAGE_SIZE_MB} MB",
            )

        # Load image
        try:
            image = Image.open(io.BytesIO(content)).convert("RGB")
        except UnidentifiedImageError:
            raise HTTPException(status_code=400, detail=f"Invalid image file: {file.filename}")

        items, visual_b64 = run_ocr_on_image(
            image,
            lang=lang,
            det=det,
            rec=rec,
            rotate=rotate,
            ocr_version=ocr_version,
            return_visual=return_visual,
        )

        res: Dict[str, Any] = {
            "filename": file.filename,
            "lang": lang,
            "ocr_version": ocr_version,
            "results": items,
        }
        if return_visual:
            res["visual"] = visual_b64
        results.append(res)

    return JSONResponse(content=results)


@app.get("/")
def root():
    return {"status": "ok"}
