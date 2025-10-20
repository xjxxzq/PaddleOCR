# OCR Image API

An HTTP API providing image OCR using PaddleOCR (CPU) with Chinese and English language support.

## Features

- API key auth via `X-API-Key` header validated against `API_KEYS` (comma-separated) or `API_KEY`
- Endpoint: `POST /ocr/image` accepting one or more images (multipart/form-data)
- Parameters (form fields or query params):
  - `lang`: `ch`, `en`, or `ch_en` (default `ch_en`)
  - `return_visual`: boolean (default `false`) — return base64 annotated image per input
  - `rotate`: boolean — enable angle classifier
  - `det`: boolean (default `true`) — enable detection
  - `rec`: boolean (default `true`) — enable recognition
  - `ocr_version`: string (default `PP-OCRv3`)
- Validation: limits total images per request and per-file size

## Environment

- `API_KEYS`: Comma-separated list of valid API keys
- `API_KEY`: Single valid API key (used in addition to `API_KEYS` if both provided)
- `MAX_IMAGES_PER_REQUEST`: Maximum number of images allowed per request (default: 10)
- `MAX_IMAGE_SIZE_MB`: Maximum size per file in MB (default: 5)
- `MOCK_OCR`: If set to 1/true, a lightweight mock OCR is used (useful for testing without PaddleOCR models)

## Install and Run

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export API_KEY=secret123
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Usage Examples

Single image:

```
curl -X POST "http://localhost:8000/ocr/image?lang=ch_en&return_visual=true" \
  -H "X-API-Key: secret123" \
  -F "images=@/path/to/image.png"
```

Multiple images:

```
curl -X POST "http://localhost:8000/ocr/image?lang=en&det=true&rec=true" \
  -H "X-API-Key: secret123" \
  -F "images=@/path/one.jpg" \
  -F "images=@/path/two.png"
```

Response format (array with one entry per input image):

```
[
  {
    "filename": "image.png",
    "lang": "ch",
    "ocr_version": "PP-OCRv3",
    "results": [
      { "text": "Hello", "score": 0.98, "bbox": [x1,y1,x2,y2,x3,y3,x4,y4] },
      ...
    ],
    "visual": "data:image/png;base64,..."  // present only when return_visual=true
  }
]
```

## Notes

- When `lang=ch_en` or `lang=ch`, the underlying engine uses PaddleOCR `lang=ch` which includes Chinese + English.
- When `rotate=true`, the PaddleOCR angle classifier is enabled.
- The service pre-initializes a default engine at startup to reduce cold-start latency.
