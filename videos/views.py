from django.shortcuts import get_object_or_404, render

from .models import Video


def video_list(request):
    videos = Video.objects.filter(is_published=True)
    return render(request, "videos/list.html", {"videos": videos})


def video_detail(request, slug):
    video = get_object_or_404(Video, slug=slug, is_published=True)
    more_videos = (
        Video.objects.filter(is_published=True)
        .exclude(pk=video.pk)
        .order_by("order", "-published_at")[:2]
    )
    return render(
        request,
        "videos/detail.html",
        {"video": video, "more_videos": more_videos},
    )
