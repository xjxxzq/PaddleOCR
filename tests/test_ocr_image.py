import io
import os

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

# Configure environment before importing app
os.environ.setdefault("API_KEY", "testkey")
os.environ.setdefault("MOCK_OCR", "1")

from app.main import app  # noqa: E402

client = TestClient(app)


def make_test_image_bytes(text: str = "Hello", size=(200, 80)) -> bytes:
    img = Image.new("RGB", size, color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    # Draw simple rectangle and text to ensure some contrast
    draw.rectangle([10, 10, size[0] - 10, size[1] - 10], outline=(0, 0, 0), width=2)
    draw.text((20, 30), text, fill=(0, 0, 0))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_auth_required():
    img_bytes = make_test_image_bytes()
    files = {"images": ("test.png", img_bytes, "image/png")}
    r = client.post("/ocr/image", files=files)
    assert r.status_code == 401


def test_ocr_smoke_success_with_mock():
    img_bytes = make_test_image_bytes("Hello")
    files = [
        ("images", ("test1.png", img_bytes, "image/png")),
        ("images", ("test2.png", img_bytes, "image/png")),
    ]
    params = {"lang": "en", "return_visual": "true"}
    headers = {"X-API-Key": "testkey"}
    r = client.post("/ocr/image", headers=headers, files=files, params=params)
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) == 2
    for item in data:
        assert "results" in item
        assert len(item["results"]) >= 1
        first = item["results"][0]
        assert "text" in first and "score" in first and "bbox" in first
        assert isinstance(first["bbox"], list)
        assert len(first["bbox"]) == 8
        assert "visual" in item and item["visual"].startswith("data:image/png;base64,")


def test_limit_images_exceeded():
    # Reduce limit for test
    os.environ["MAX_IMAGES_PER_REQUEST"] = "1"
    img_bytes = make_test_image_bytes()
    files = [
        ("images", ("test1.png", img_bytes, "image/png")),
        ("images", ("test2.png", img_bytes, "image/png")),
    ]
    headers = {"X-API-Key": "testkey"}
    r = client.post("/ocr/image", headers=headers, files=files)
    assert r.status_code == 400
    # Reset for other tests
    os.environ.pop("MAX_IMAGES_PER_REQUEST", None)


def test_invalid_content_type():
    headers = {"X-API-Key": "testkey"}
    files = {"images": ("file.txt", b"not an image", "text/plain")}
    r = client.post("/ocr/image", headers=headers, files=files)
    assert r.status_code == 400
