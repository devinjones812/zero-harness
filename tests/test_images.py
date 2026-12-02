import base64
import io

import pytest
from PIL import Image
from pillow_heif import register_heif_opener

from zero_harness import images

register_heif_opener()


def decode(item):
    header, data = item["image_url"].split(",", 1)
    return header, Image.open(io.BytesIO(base64.b64decode(data)))


def test_small_image_is_sent_unchanged(tmp_path):
    path = tmp_path / "small.png"
    Image.new("RGB", (100, 50), "red").save(path)
    url = images.content(str(path))["image_url"]
    assert url == "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def test_large_image_and_heic_become_jpeg(tmp_path):
    big = tmp_path / "big.png"
    Image.new("RGB", (4000, 1000), "red").save(big)
    header, image = decode(images.content(str(big)))
    assert header == "data:image/jpeg;base64"
    assert image.size == (2000, 500)

    heic = tmp_path / "photo.heic"
    Image.new("RGB", (300, 200), "blue").save(heic)
    header, image = decode(images.content(str(heic)))
    assert header == "data:image/jpeg;base64"
    assert image.size == (300, 200)


def test_unreadable_image(tmp_path):
    path = tmp_path / "broken.png"
    path.write_bytes(b"not an image")
    with pytest.raises(ValueError, match="could not read broken.png"):
        images.content(str(path))
