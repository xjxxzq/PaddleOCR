import base64
import io
import os
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

from .config import USE_MOCK_OCR

# Lazy import PaddleOCR to avoid heavy import during environments that do not need it
try:
    if not USE_MOCK_OCR:
        from paddleocr import PaddleOCR, draw_ocr  # type: ignore
    else:
        PaddleOCR = None  # type: ignore
        draw_ocr = None  # type: ignore
except Exception:
    PaddleOCR = None  # type: ignore
    draw_ocr = None  # type: ignore


# Cache OCR engines by configuration
_OCR_ENGINES: Dict[Tuple[str, bool, bool, bool, str], Any] = {}


def normalize_lang(lang: str) -> str:
    lang = (lang or "ch_en").lower()
    if lang in ("ch_en", "ch", "zh", "zh_cn", "chinese"):
        return "ch"
    if lang in ("en", "english"):
        return "en"
    return "ch"


def get_engine(lang: str, det: bool, rec: bool, rotate: bool, ocr_version: str):
    key = (normalize_lang(lang), bool(det), bool(rec), bool(rotate), (ocr_version or "PP-OCRv3"))
    if USE_MOCK_OCR:
        return "MOCK"
    if key in _OCR_ENGINES:
        return _OCR_ENGINES[key]
    if PaddleOCR is None:
        raise RuntimeError(
            "PaddleOCR is not available. Ensure paddleocr and paddlepaddle are installed, "
            "or set MOCK_OCR=1 for testing."
        )

    engine = PaddleOCR(
        use_angle_cls=rotate,
        lang=key[0],
        det=det,
        rec=rec,
        ocr_version=key[4],
        show_log=False,
    )
    _OCR_ENGINES[key] = engine
    return engine


# Run OCR on a PIL image and return list of dicts {text, score, bbox}

def run_ocr_on_image(
    image: Image.Image,
    *,
    lang: str = "ch_en",
    det: bool = True,
    rec: bool = True,
    rotate: bool = False,
    ocr_version: str = "PP-OCRv3",
    return_visual: bool = False,
) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    if USE_MOCK_OCR:
        w, h = image.size
        bbox = [0, 0, w, 0, w, h, 0, h]
        items = [
            {
                "text": "mock",
                "score": 0.99,
                "bbox": bbox,
            }
        ]
        visual_b64 = None
        if return_visual:
            img = image.copy().convert("RGBA")
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            visual_b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")
        return items, visual_b64

    engine = get_engine(lang, det, rec, rotate, ocr_version)

    # PaddleOCR accepts ndarray, path, or bytes. We'll feed the PIL image as numpy array
    import numpy as np

    img_np = np.array(image.convert("RGB"))
    result = engine.ocr(img_np, cls=rotate)

    # result is a list per image (here only one): [ [ (box, (text, score)), ... ] ]
    lines = result[0] if result else []
    items: List[Dict[str, Any]] = []
    boxes: List[List[List[float]]] = []
    txts: List[str] = []
    scores: List[float] = []

    for line in lines:
        box = line[0]
        text = line[1][0]
        score = float(line[1][1])
        flat_box: List[float] = [float(coord) for point in box for coord in point]
        items.append(
            {
                "text": text,
                "score": score,
                "bbox": flat_box,
            }
        )
        boxes.append(box)
        txts.append(text)
        scores.append(score)

    visual_b64: Optional[str] = None
    if return_visual:
        if draw_ocr is None:
            # Fallback: just return the image itself
            buf = io.BytesIO()
            image.save(buf, format="PNG")
            visual_b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")
        else:
            im_show = draw_ocr(image.convert("RGB"), boxes, txts, scores)
            im_show = Image.fromarray(im_show)
            buf = io.BytesIO()
            im_show.save(buf, format="PNG")
            visual_b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")

    return items, visual_b64
