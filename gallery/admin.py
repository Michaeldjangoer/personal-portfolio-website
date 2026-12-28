from django.contrib import admin, messages
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.html import format_html

from .forms import GalleryBulkFormSet
from .models import GalleryCategory, GalleryImage


@admin.register(GalleryCategory)
class GalleryCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "order", "image_count")
    list_editable = ("order",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Images")
    def image_count(self, obj):
        return obj.images.count()


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    change_list_template = "admin/gallery/galleryimage/change_list.html"
    list_display = (
        "preview",
        "title",
        "category",
        "featured",
        "is_published",
        "order",
        "created_at",
    )
    list_display_links = ("preview", "title")
    list_editable = ("featured", "is_published", "order")
    list_filter = ("is_published", "featured", "category")
    search_fields = ("title", "description", "alt_text", "software")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("rendition_preview", "width", "height", "created_at")
    list_per_page = 30
    fieldsets = (
        (
            "Image",
            {
                "fields": (
                    "image",
                    "rendition_preview",
                    "title",
                    "slug",
                    "description",
                    "category",
                    "alt_text",
                    "software",
                )
            },
        ),
        ("Publishing", {"fields": ("featured", "is_published", "order")}),
        ("File details", {"fields": ("width", "height", "created_at")}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("category")

    def get_urls(self):
        custom_urls = [
            path(
                "bulk-upload/",
                self.admin_site.admin_view(self.bulk_upload_view),
                name="gallery_galleryimage_bulk_upload",
            ),
        ]
        return custom_urls + super().get_urls()

    @admin.display(description="Preview")
    def preview(self, obj):
        if obj and obj.thumb:
            return format_html(
                '<img src="{}" alt="" class="admin-gallery-thumb">',
                obj.thumb.url,
            )
        return "—"

    @admin.display(description="Generated rendition")
    def rendition_preview(self, obj):
        if obj and obj.display_image:
            return format_html(
                '<img src="{}" alt="" class="admin-gallery-preview">'
                '<p class="help">Display rendition: {} × {} px, WebP. '
                "The original stays stored untouched.</p>",
                obj.display_image.url,
                obj.width or "?",
                obj.height or "?",
            )
        return "The display and thumbnail renditions are created when you save an image."

    def bulk_upload_view(self, request):
        if request.method == "POST":
            formset = GalleryBulkFormSet(request.POST, request.FILES)
            if formset.is_valid():
                saved = 0
                for form in formset.forms:
                    cleaned = getattr(form, "cleaned_data", None)
                    if not cleaned or not cleaned.get("image"):
                        continue
                    instance = form.save(commit=False)
                    instance.slug = ""
                    instance.save()
                    saved += 1
                if saved:
                    self.message_user(
                        request,
                        f"{saved} image{'s' if saved != 1 else ''} uploaded. "
                        "Titles and descriptions can still be edited here any time.",
                        messages.SUCCESS,
                    )
                else:
                    self.message_user(
                        request, "No images were selected, so nothing was uploaded.", messages.WARNING
                    )
                return redirect("admin:gallery_galleryimage_changelist")
        else:
            formset = GalleryBulkFormSet(queryset=GalleryImage.objects.none())

        context = {
            **self.admin_site.each_context(request),
            "title": "Upload multiple images",
            "subtitle": "Add several renders at once, each with its own title and short description.",
            "formset": formset,
            "opts": self.model._meta,
            "has_view_permission": self.has_view_permission(request),
            "changelist_url": reverse("admin:gallery_galleryimage_changelist"),
            "media": self.media + formset.media,
        }
        return TemplateResponse(
            request, "admin/gallery/galleryimage/bulk_upload.html", context
        )
