import io

import pytest
from PIL import Image

from app.images import ImageError, make_claude_copy, measure_shape, open_image


def make_png(size: tuple[int, int], colour: tuple[int, ...] = (255, 0, 0, 255)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGBA", size, colour).save(buffer, "PNG")
    return buffer.getvalue()


@pytest.mark.parametrize(
    ("width", "height", "shape"),
    [
        (1254, 1254, "1:1"),
        (941, 1672, "9:16"),
        (1080, 1350, "4:5"),
        (1920, 1080, "16:9"),
        (1200, 628, "1.91:1"),
        (3000, 1000, "Other"),
    ],
)
def test_measure_shape(width, height, shape):
    assert measure_shape(width, height) == shape


def test_transparent_area_becomes_white():
    assert open_image(make_png((10, 10), (0, 0, 0, 0))).getpixel((5, 5)) == (255, 255, 255)


def test_claude_copy_is_a_smaller_jpeg():
    copy = Image.open(io.BytesIO(make_claude_copy(open_image(make_png((4000, 2000))))))
    assert (copy.format, copy.size) == ("JPEG", (1568, 784))


def test_broken_file_gives_a_clear_error():
    with pytest.raises(ImageError):
        open_image(b"not an image")


def test_16_bit_grey_image_keeps_its_grey():
    buffer = io.BytesIO()
    Image.new("I;16", (10, 10), 90 * 256).save(buffer, "PNG")
    assert open_image(buffer.getvalue()).getpixel((5, 5)) == (90, 90, 90)
