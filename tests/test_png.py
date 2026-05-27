from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image

from tests.conftest import FONT_PATH
from png_gen import generate_png


def test_returns_bytes_io():
    buf = generate_png("AL", "#1565C0", 200, FONT_PATH, 80)
    assert isinstance(buf, BytesIO)


def test_output_is_valid_png():
    buf = generate_png("AL", "#1565C0", 200, FONT_PATH, 80)
    img = Image.open(buf)
    assert img.format == "PNG"


def test_output_dimensions():
    buf = generate_png("AL", "#1565C0", 200, FONT_PATH, 80)
    img = Image.open(buf)
    assert img.size == (200, 200)


def test_single_initial_renders():
    buf = generate_png("J", "#AD1457", 200, FONT_PATH, 100)
    img = Image.open(buf)
    assert img.size == (200, 200)


def test_custom_size():
    buf = generate_png("JS", "#2E7D32", 128, FONT_PATH, 50)
    img = Image.open(buf)
    assert img.size == (128, 128)


def test_background_color_visible():
    buf = generate_png("AL", "#FF0000", 200, FONT_PATH, 80)
    img = Image.open(buf).convert("RGB")
    # Top-left corner is outside the circle → white
    corner = img.getpixel((0, 0))
    assert corner == (255, 255, 255)


def test_buffer_is_rewound():
    buf = generate_png("AL", "#1565C0", 200, FONT_PATH, 80)
    assert buf.tell() == 0
