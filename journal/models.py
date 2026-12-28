import math
import re

from django.db import models
from django.urls import reverse
from django.utils import timezone

from core.models import unique_slugify


class Article(models.Model):
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, blank=True, allow_unicode=False)
    topic = models.CharField(
        max_length=60,
        blank=True,
        default="Studio Notes",
        help_text="Short label shown on article cards, e.g. Process or Studio Notes.",
    )
    excerpt = models.TextField(
        max_length=320,
        help_text="One or two sentences shown in the journal list and on the homepage.",
    )
    cover_image = models.ImageField(
        upload_to="journal/covers/%Y/%m/",
        blank=True,
        help_text="Optional cover image. Landscape images around 1600x1000 work best.",
    )
    body = models.TextField(
        help_text="Article body in Markdown. Supports headings, lists, links, quotes, and images."
    )
    featured = models.BooleanField(
        default=False, help_text="Featured articles are preferred for homepage previews."
    )
    is_published = models.BooleanField(default=True)
    published_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_at"]
        verbose_name = "article"
        verbose_name_plural = "articles"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slugify(self, self.title, max_length=200)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("journal:detail", kwargs={"slug": self.slug})

    @property
    def reading_time(self):
        words = re.findall(r"[A-Za-z0-9']+", self.body or "")
        return max(1, math.ceil(len(words) / 200))
