"""Shared helpers for the portfolio test-suite."""

import io
import shutil
import tempfile

from django.test import TestCase, override_settings
from PIL import Image


def image_bytes(size=(640, 480), color=(36, 56, 255), image_format="JPEG", mode="RGB"):
    """Return encoded image bytes without touching disk."""
    buffer = io.BytesIO()
    image = Image.new(mode, size, color)
    image.save(buffer, format=image_format)
    return buffer.getvalue()


class MediaTestCase(TestCase):
    """TestCase that points MEDIA_ROOT at a throwaway directory."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._media_dir = tempfile.mkdtemp(prefix="portfolio-test-media-")
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._media_override.enable()

    @classmethod
    def tearDownClass(cls):
        cls._media_override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)
        super().tearDownClass()
