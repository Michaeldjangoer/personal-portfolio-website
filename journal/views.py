from django.shortcuts import get_object_or_404, render

from .models import Article


def article_list(request):
    articles = Article.objects.filter(is_published=True)
    return render(request, "journal/list.html", {"articles": articles})


def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, is_published=True)
    more_articles = (
        Article.objects.filter(is_published=True)
        .exclude(pk=article.pk)
        .order_by("-published_at")[:2]
    )
    return render(
        request,
        "journal/detail.html",
        {"article": article, "more_articles": more_articles},
    )
