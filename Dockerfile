# syntax=docker/dockerfile:1
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PADDLEOCR_HOME=/opt/paddleocr

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       poppler-utils libgl1 libglib2.0-0 curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Pre-download lightweight PP-OCR models to reduce cold start.
# This step instantiates PaddleOCR and runs a tiny inference on a blank image
# so that the default models are downloaded into $PADDLEOCR_HOME
RUN python - <<'PY'
from paddleocr import PaddleOCR
import numpy as np
ocr = PaddleOCR(use_angle_cls=True, lang='en', use_gpu=False)
# Run a quick inference on a tiny blank image to trigger model downloads
img = np.zeros((12, 12, 3), dtype='uint8')
_ = ocr.ocr(img)
print('PaddleOCR models pre-downloaded to:', __import__('os').environ.get('PADDLEOCR_HOME'))
PY

# Create a non-root user and set permissions
RUN useradd -m -u 10001 appuser \
    && mkdir -p /opt/paddleocr \
    && chown -R appuser:appuser /app /opt/paddleocr

COPY . /app

USER appuser
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
