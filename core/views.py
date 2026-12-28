from django.shortcuts import get_object_or_404, render

from gallery.models import GalleryImage
from journal.models import Article
from videos.models import Video

from .models import Project, Skill


def _skill_groups():
    groups = []
    for skill in Skill.objects.filter(is_active=True):
        if not groups or groups[-1]["name"] != skill.category:
            groups.append({"name": skill.category, "skills": []})
        groups[-1]["skills"].append(skill)
    return groups


def home(request):
    gallery_images = list(
        GalleryImage.objects.filter(is_published=True).select_related("category")
    )
    pool = [image for image in gallery_images if image.featured] + [
        image for image in gallery_images if not image.featured
    ]
    hero_image = pool[0] if pool else None
    mosaic_images = pool[1:4]

    projects = list(Project.objects.filter(is_published=True, featured=True)[:4])
    if not projects:
        projects = list(Project.objects.filter(is_published=True)[:3])

    articles = list(
        Article.objects.filter(is_published=True).order_by("-featured", "-published_at")[:2]
    )
    videos = Video.objects.filter(is_published=True)
    featured_video = videos.filter(featured=True).first() or videos.first()

    payload_images = ([hero_image] if hero_image else []) + mosaic_images
    context = {
        "hero_image": hero_image,
        "mosaic_images": mosaic_images,
        "featured_payload": [image.as_lightbox_payload() for image in payload_images],
        "skill_groups": _skill_groups(),
        "projects": projects,
        "articles": articles,
        "featured_video": featured_video,
    }
    return render(request, "core/home.html", context)


def project_list(request):
    projects = Project.objects.filter(is_published=True)
    return render(request, "core/project_list.html", {"projects": projects})


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug, is_published=True)
    more_projects = (
        Project.objects.filter(is_published=True)
        .exclude(pk=project.pk)
        .order_by("order", "-created_at")[:3]
    )
    return render(
        request,
        "core/project_detail.html",
        {"project": project, "more_projects": more_projects},
    )
