import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone

from core.models import unique_slugify

YOUTUBE_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")
ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".webm", ".mov", ".m4v", ".ogv"}


def extract_youtube_id(url):
    """Return the 11-character video ID from common YouTube URL formats."""
    if not url:
        return ""
    value = url.strip()
    if "://" not in value:
        value = f"https://{value}"
    try:
        parsed = urlparse(value)
    except ValueError:
        return ""

    host = (parsed.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]

    candidate = ""
    if host == "youtu.be":
        candidate = parsed.path.strip("/").split("/")[0]
    elif host in {
        "youtube.com",
        "m.youtube.com",
        "music.youtube.com",
        "youtube-nocookie.com",
    }:
        if parsed.path == "/watch":
            candidate = parse_qs(parsed.query).get("v", [""])[0]
        elif parsed.path.startswith(("/embed/", "/shorts/", "/live/", "/v/")):
            parts = parsed.path.strip("/").split("/")
            candidate = parts[1] if len(parts) > 1 else ""

    return candidate if YOUTUBE_ID_PATTERN.match(candidate) else ""


class Video(models.Model):
    class SourceType(models.TextChoices):
        YOUTUBE = "youtube", "YouTube link"
        UPLOAD = "upload", "Uploaded video"

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, blank=True, allow_unicode=False)
    description = models.TextField(
        max_length=600,
        blank=True,
        help_text="A short description shown on the video page.",
    )
    source_type = models.CharField(
        max_length=10, choices=SourceType.choices, default=SourceType.YOUTUBE
    )
    youtube_url = models.URLField(
        max_length=300,
        blank=True,
        help_text="Paste a YouTube watch, youtu.be, Shorts, live, or embed link.",
    )
    video_file = models.FileField(
        upload_to="videos/files/%Y/%m/",
        blank=True,
        help_text="Upload an MP4, WebM, or MOV file when using Uploaded video.",
    )
    poster = models.ImageField(
        upload_to="videos/posters/%Y/%m/",
        blank=True,
        help_text="Optional poster image. For uploads, this is shown before playback. YouTube links use the video thumbnail automatically.",
    )
    featured = models.BooleanField(
        default=False, help_text="Featured videos appear on the homepage."
    )
    is_published = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(
        default=0, help_text="Lower numbers appear first."
    )
    published_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "-published_at"]
        verbose_name = "video"
        verbose_name_plural = "videos"

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        errors = {}

        if self.source_type == self.SourceType.YOUTUBE:
            if not self.youtube_url:
                errors["youtube_url"] = "Paste a YouTube link, or switch the source to Uploaded video."
            elif not self.youtube_id:
                errors["youtube_url"] = (
                    "That doesn't look like a YouTube link. Use a watch, youtu.be, "
                    "Shorts, live, or embed URL."
                )
            if self.video_file:
                errors["video_file"] = (
                    "Remove the uploaded file, or switch the source to Uploaded video."
                )
        else:
            if not self.video_file:
                errors["video_file"] = (
                    "Upload a video file, or switch the source to YouTube link."
                )
            elif Path(self.video_file.name).suffix.lower() not in ALLOWED_VIDEO_EXTENSIONS:
                errors["video_file"] = (
                    "Use an MP4, WebM, MOV, M4V, or OGV file so browsers can play it."
                )
            if self.youtube_url:
                errors["youtube_url"] = (
                    "Clear the YouTube link, or switch the source to YouTube link."
                )

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slugify(self, self.title, max_length=200)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("videos:detail", kwargs={"slug": self.slug})

    @property
    def youtube_id(self):
        return extract_youtube_id(self.youtube_url)

    @property
    def embed_url(self):
        if not self.youtube_id:
            return ""
        return (
            f"https://www.youtube-nocookie.com/embed/{self.youtube_id}"
            "?rel=0&modestbranding=1"
        )

    @property
    def thumbnail_url(self):
        if self.source_type == self.SourceType.YOUTUBE and self.youtube_id:
            return f"https://i.ytimg.com/vi/{self.youtube_id}/hqdefault.jpg"
        if self.poster:
            return self.poster.url
        return ""

    @property
    def is_upload(self):
        return self.source_type == self.SourceType.UPLOAD

    @property
    def source_label(self):
        return self.get_source_type_display()
