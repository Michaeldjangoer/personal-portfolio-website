import uuid
from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.urls import reverse
from PIL import Image, ImageOps

from core.models import unique_slugify

FIELD_COLOR = (236, 238, 232)


def gallery_upload_path(instance, filename):
    """Store originals under a collision-proof name while keeping the extension."""
    extension = Path(filename).suffix.lower() or ".img"
    return f"gallery/originals/{uuid.uuid4().hex}{extension}"


def _webp_name(title):
    stem = "".join(ch.lower() if ch.isalnum() else "-" for ch in (title or "render"))
    stem = "-".join(part for part in stem.split("-") if part)[:48] or "render"
    # FieldFile.save() prefixes this with the field's upload_to folder.
    return f"{stem}-{uuid.uuid4().hex[:8]}.webp"


def _read_source_bytes(field_file):
    """Return the bytes of a source image without leaving an open file handle.

    A newly assigned upload is still uncommitted and lives in memory, so it is
    read and rewound in place for Django to store afterwards. A file that is
    already committed (for example by the seed command) is opened from storage
    and closed again, which matters on Windows where open files cannot be
    replaced or deleted.
    """
    if getattr(field_file, "_committed", False):
        with field_file.storage.open(field_file.name, "rb") as handle:
            return handle.read()
    source = field_file.file
    source.seek(0)
    data = source.read()
    source.seek(0)
    return data


def _render_webp(source_bytes, max_edge, quality):
    """Convert image bytes to a flattened, resized WebP byte string and its size."""
    with Image.open(BytesIO(source_bytes)) as image:
        image = ImageOps.exif_transpose(image)
        if image.mode in ("RGBA", "LA") or (
            image.mode == "P" and "transparency" in image.info
        ):
            rgba = image.convert("RGBA")
            flattened = Image.new("RGB", rgba.size, FIELD_COLOR)
            flattened.paste(rgba, mask=rgba.getchannel("A"))
            image = flattened
        elif image.mode != "RGB":
            image = image.convert("RGB")
        image.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
        buffer = BytesIO()
        image.save(buffer, format="WEBP", quality=quality, method=4)
        return buffer.getvalue(), image.size


class GalleryCategory(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, blank=True, allow_unicode=False)
    description = models.CharField(max_length=200, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "gallery categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slugify(self, self.name, max_length=90)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return f"{reverse('gallery:index')}?category={self.slug}"


class GalleryImage(models.Model):
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, blank=True, allow_unicode=False)
    description = models.TextField(
        max_length=500,
        help_text="A short caption: what the piece is, what you explored, or the tools used.",
    )
    category = models.ForeignKey(
        GalleryCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="images",
    )
    image = models.ImageField(
        upload_to=gallery_upload_path,
        help_text="Original upload. JPG, PNG, WebP, or TIFF. Display and thumbnail renditions are generated automatically.",
    )
    display_image = models.ImageField(
        upload_to="gallery/display/", blank=True, editable=False
    )
    thumbnail = models.ImageField(
        upload_to="gallery/thumbnails/", blank=True, editable=False
    )
    width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    height = models.PositiveIntegerField(null=True, blank=True, editable=False)
    alt_text = models.CharField(
        max_length=220,
        blank=True,
        help_text="Describe the image for screen readers. Falls back to the title.",
    )
    software = models.CharField(
        max_length=160,
        blank=True,
        help_text="Optional tools used, e.g. Blender, Substance Painter, Photoshop.",
    )
    featured = models.BooleanField(
        default=False, help_text="Featured images appear on the homepage."
    )
    is_published = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(
        default=0, help_text="Lower numbers appear first."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]
        verbose_name = "gallery image"
        verbose_name_plural = "gallery images"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        previous = None
        if not self._state.adding and self.pk:
            previous = (
                GalleryImage.objects.filter(pk=self.pk)
                .only("image", "display_image", "thumbnail")
                .first()
            )

        image_changed = previous is None or previous.image.name != self.image.name
        if not self.image:
            self.display_image = ""
            self.thumbnail = ""
            self.width = None
            self.height = None
        elif image_changed or not self.display_image or not self.thumbnail:
            # Read the upload once, then rewind so Django can still store the original.
            source_bytes = _read_source_bytes(self.image)
            display_bytes, size = _render_webp(source_bytes, 1800, 86)
            thumb_bytes, _ = _render_webp(source_bytes, 800, 80)
            self.display_image.save(
                _webp_name(self.title), ContentFile(display_bytes), save=False
            )
            self.thumbnail.save(
                _webp_name(self.title), ContentFile(thumb_bytes), save=False
            )
            self.width, self.height = size

        if not self.slug:
            self.slug = unique_slugify(self, self.title)

        super().save(*args, **kwargs)

        if previous and image_changed:
            for field_name in ("image", "display_image", "thumbnail"):
                old_name = getattr(previous, field_name).name
                new_name = getattr(self, field_name).name
                if old_name and old_name != new_name:
                    getattr(previous, field_name).storage.delete(old_name)

    def get_absolute_url(self):
        return f"{reverse('gallery:index')}?frame={self.slug}"

    @property
    def display(self):
        return self.display_image or self.image

    @property
    def thumb(self):
        return self.thumbnail or self.display

    @property
    def orientation(self):
        if not self.width or not self.height:
            return "landscape"
        ratio = self.width / self.height
        if ratio > 1.15:
            return "landscape"
        if ratio < 0.85:
            return "portrait"
        return "square"

    def as_lightbox_payload(self):
        return {
            "slug": self.slug,
            "title": self.title,
            "description": self.description,
            "category": self.category.name if self.category else "",
            "software": self.software,
            "src": self.display.url if self.display else "",
            "width": self.width or 1600,
            "height": self.height or 1200,
            "alt": self.alt_text or self.title,
            "url": self.get_absolute_url(),
        }


@receiver(post_delete, sender=GalleryImage)
def delete_gallery_files(sender, instance, **kwargs):
    for field_name in ("image", "display_image", "thumbnail"):
        field_file = getattr(instance, field_name)
        if field_file and field_file.name:
            field_file.storage.delete(field_file.name)
