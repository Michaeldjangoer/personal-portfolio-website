from django.contrib import admin
from django.utils.html import format_html

from .models import Article


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "topic",
        "featured",
        "is_published",
        "published_at",
        "reading_time_display",
    )
    list_editable = ("featured", "is_published")
    list_filter = ("is_published", "featured", "topic")
    search_fields = ("title", "excerpt", "body", "topic")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "published_at"
    readonly_fields = ("cover_preview", "created_at", "updated_at")
    fieldsets = (
        (
            "Article",
            {
                "fields": (
                    "title",
                    "slug",
                    "topic",
                    "excerpt",
                    "cover_image",
                    "cover_preview",
                    "body",
                )
            },
        ),
        ("Publishing", {"fields": ("featured", "is_published", "published_at")}),
        ("Details", {"fields": ("created_at", "updated_at")}),
    )

    @admin.display(description="Reading time")
    def reading_time_display(self, obj):
        return f"{obj.reading_time} min"

    @admin.display(description="Cover preview")
    def cover_preview(self, obj):
        if obj and obj.cover_image:
            return format_html(
                '<img src="{}" alt="" style="max-width:320px;height:auto;border-radius:4px;">',
                obj.cover_image.url,
            )
        return "No cover uploaded yet."
