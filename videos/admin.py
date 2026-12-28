from django.contrib import admin
from django.utils.html import format_html

from .models import Video


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "source_type",
        "featured",
        "is_published",
        "order",
        "published_at",
    )
    list_editable = ("featured", "is_published", "order")
    list_filter = ("source_type", "featured", "is_published")
    search_fields = ("title", "description", "youtube_url")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("poster_preview", "created_at", "updated_at")
    fieldsets = (
        (
            "Video",
            {
                "fields": (
                    "title",
                    "slug",
                    "description",
                    "source_type",
                    "youtube_url",
                    "video_file",
                    "poster",
                    "poster_preview",
                )
            },
        ),
        ("Publishing", {"fields": ("featured", "is_published", "order", "published_at")}),
        ("Details", {"fields": ("created_at", "updated_at")}),
    )

    @admin.display(description="Poster preview")
    def poster_preview(self, obj):
        if obj and obj.poster:
            return format_html(
                '<img src="{}" alt="" style="max-width:320px;height:auto;border-radius:4px;">',
                obj.poster.url,
            )
        return "No poster uploaded. YouTube links fetch their own thumbnail automatically."
