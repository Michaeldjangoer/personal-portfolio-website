from django.db.models import Count, Q
from django.shortcuts import render
from django.urls import reverse

from .models import GalleryCategory, GalleryImage


def gallery(request):
    images = list(
        GalleryImage.objects.filter(is_published=True).select_related("category")
    )
    categories = (
        GalleryCategory.objects.annotate(
            published_count=Count(
                "images", filter=Q(images__is_published=True)
            )
        )
        .filter(published_count__gt=0)
        .order_by("order", "name")
    )
    context = {
        "images": images,
        "categories": categories,
        "gallery_payload": [image.as_lightbox_payload() for image in images],
        "initial_category": request.GET.get("category", ""),
        "initial_frame": request.GET.get("frame", ""),
        "admin_bulk_upload_url": reverse("admin:gallery_galleryimage_bulk_upload"),
    }
    return render(request, "gallery/gallery.html", context)
