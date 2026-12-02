"""Images in user messages: a path to an image file in the text attaches it. HEIC files, and images over MAX_EDGE, become
a JPEG through Pillow."""

import base64
import io
import mimetypes
import re
from pathlib import Path

from zero_harness.ui.notes import note

EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".heic", ".heif"}
CONVERT = {".heic", ".heif"}
MAX_EDGE = 2000

# A path dragged into a terminal escapes spaces as "\ ". macOS screenshot names contain U+202F,
# so match any character except a plain space, tab, newline, or backslash.
IMAGE_PATH = re.compile(r"(?:[^ \t\n\\]|\\ )+\.(?:png|jpe?g|gif|webp|heic|heif)", re.IGNORECASE)


def is_image(path: str) -> bool:
    return Path(path).suffix.lower() in EXTENSIONS


def content(path: str) -> dict:
    """An input_image item with the file inlined as a data URL.

    Images within MAX_EDGE are sent unchanged. Larger ones and HEIC become a JPEG at most MAX_EDGE px wide or tall.
    """
    from PIL import Image, ImageOps  # imported here: Pillow adds startup time and most sessions send no images
    from pillow_heif import register_heif_opener

    register_heif_opener()
    file = Path(path).expanduser()
    try:
        with Image.open(file) as image:
            if max(image.size) <= MAX_EDGE and file.suffix.lower() not in CONVERT:
                mime, data = mimetypes.guess_type(file)[0], file.read_bytes()
            else:
                image = ImageOps.exif_transpose(image).convert("RGB")
                image.thumbnail((MAX_EDGE, MAX_EDGE))
                buffer = io.BytesIO()
                image.save(buffer, "JPEG", quality=85)
                mime, data = "image/jpeg", buffer.getvalue()
    except OSError as error:  # Pillow's UnidentifiedImageError is an OSError
        raise ValueError(f"could not read {file.name}. Export it as PNG or JPEG and try again.") from error
    return {"type": "input_image", "image_url": f"data:{mime};base64,{base64.b64encode(data).decode()}"}


def user_message(text: str) -> dict:
    """A user message. Image file paths in the text are attached as images; failures become a note."""
    paths = [match.replace("\\ ", " ") for match in IMAGE_PATH.findall(text)]
    attached = []
    for path in paths:
        if not Path(path).expanduser().is_file():
            continue
        try:
            attached.append(content(path))
        except (ValueError, OSError) as error:
            note(f"[image] {error}")
            text += f"\n(image not attached: {error})"
    if not attached:
        return {"role": "user", "content": text}
    return {"role": "user", "content": [{"type": "input_text", "text": text}, *attached]}
