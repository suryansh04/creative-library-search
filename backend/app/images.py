"""Image work that needs no AI: shape, small picture, and the copy that Claude reads."""

import io
from pathlib import Path

from PIL import Image, ImageOps

from app.models import Shape

SHAPE_RATIOS = {
    Shape.SQUARE: 1 / 1,
    Shape.PORTRAIT: 4 / 5,
    Shape.VERTICAL: 9 / 16,
    Shape.LANDSCAPE: 16 / 9,
    Shape.LINK_PREVIEW: 1.91 / 1,
}
SHAPE_TOLERANCE = 0.03
CLAUDE_IMAGE_SIZE = 1568
THUMBNAIL_SIZE = 640


class ImageError(Exception):
    """The file is not an image that we can read."""


def open_image(content: bytes) -> Image.Image:
    try:
        image = ImageOps.exif_transpose(Image.open(io.BytesIO(content)))
        if image.mode.startswith("I;16"):
            # A direct change from 16-bit grey makes almost all areas white.
            image = image.convert("I").point(lambda level: level / 256).convert("L")
        image = image.convert("RGBA")
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        raise ImageError(f"Cannot read the image: {error}") from error
    # JPEG has no transparency. Without this, transparent areas become black.
    white = Image.new("RGBA", image.size, "white")
    return Image.alpha_composite(white, image).convert("RGB")


def measure_shape(width: int, height: int) -> Shape:
    def distance(shape: Shape) -> float:
        return abs(width / height / SHAPE_RATIOS[shape] - 1)

    nearest = min(SHAPE_RATIOS, key=distance)
    return nearest if distance(nearest) <= SHAPE_TOLERANCE else Shape.OTHER


def make_claude_copy(image: Image.Image) -> bytes:
    """Make a smaller JPEG. It stays sharp enough for small text and it costs less to read."""
    return _to_jpeg(image, CLAUDE_IMAGE_SIZE)


def save_thumbnail(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(_to_jpeg(image, THUMBNAIL_SIZE))


def _to_jpeg(image: Image.Image, longest_side: int) -> bytes:
    copy = image.copy()
    copy.thumbnail((longest_side, longest_side))
    buffer = io.BytesIO()
    copy.save(buffer, "JPEG", quality=90)
    return buffer.getvalue()
