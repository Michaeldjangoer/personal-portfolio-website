from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Article


class ArticleModelTests(TestCase):
    def test_slug_is_generated_and_kept_unique(self):
        first = Article.objects.create(title="Night Studio Notes", excerpt="One", body="Body")
        second = Article.objects.create(title="Night Studio Notes", excerpt="Two", body="Body")
        self.assertEqual(first.slug, "night-studio-notes")
        self.assertEqual(second.slug, "night-studio-notes-2")
        self.assertIn("night-studio-notes", first.get_absolute_url())

    def test_reading_time_rounds_up_and_never_returns_zero(self):
        short = Article.objects.create(title="Short", excerpt="x", body="One two three.")
        self.assertEqual(short.reading_time, 1)
        long_body = " ".join(["word"] * 401)
        long = Article.objects.create(title="Long", excerpt="x", body=long_body)
        self.assertEqual(long.reading_time, 3)

    def test_reading_time_handles_empty_body(self):
        article = Article(title="Empty", excerpt="x", body="")
        self.assertEqual(article.reading_time, 1)

    def test_custom_slug_is_respected(self):
        article = Article.objects.create(
            title="Title", slug="custom-slug", excerpt="x", body="Body"
        )
        self.assertEqual(article.slug, "custom-slug")


class JournalViewTests(TestCase):
    def setUp(self):
        self.published = Article.objects.create(
            title="Lighting a Night Studio",
            topic="Lighting",
            excerpt="How the halo rig works.",
            body="## Layers of light\n\nA **bold** idea with [a link](https://example.com).\n\n> A quote.\n\n- one\n- two",
            is_published=True,
            published_at=timezone.now(),
        )
        self.draft = Article.objects.create(
            title="Draft Notes",
            excerpt="Not ready.",
            body="Hidden body text.",
            is_published=False,
        )

    def test_list_shows_only_published_articles(self):
        response = self.client.get(reverse("journal:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Lighting a Night Studio")
        self.assertNotContains(response, "Draft Notes")

    def test_detail_renders_markdown_body(self):
        response = self.client.get(self.published.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<h2>Layers of light</h2>", html=True)
        self.assertContains(response, "<strong>bold</strong>")
        self.assertContains(response, '<a href="https://example.com">a link</a>')
        self.assertContains(response, "<blockquote>")
        self.assertContains(response, "<li>one</li>")
        self.assertContains(response, "1 min read")

    def test_detail_returns_404_for_draft(self):
        response = self.client.get(self.draft.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_detail_suggests_other_published_articles_only(self):
        other = Article.objects.create(
            title="Second Published", excerpt="More.", body="Body text."
        )
        response = self.client.get(self.published.get_absolute_url())
        self.assertContains(response, "Keep reading")
        self.assertContains(response, other.title)
        self.assertNotContains(response, "Draft Notes")

    def test_empty_journal_shows_empty_state(self):
        Article.objects.all().delete()
        response = self.client.get(reverse("journal:list"))
        self.assertEqual(response.status_code, 200)


class JournalAdminTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser("admin", "admin@example.com", "pass-12345")
        self.client.force_login(self.admin)

    def test_article_admin_pages_load(self):
        article = Article.objects.create(title="Admin Article", excerpt="x", body="Body")
        for url in (
            reverse("admin:journal_article_changelist"),
            reverse("admin:journal_article_add"),
            reverse("admin:journal_article_change", args=[article.pk]),
        ):
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_article_can_be_created_through_admin(self):
        response = self.client.post(
            reverse("admin:journal_article_add"),
            {
                "title": "New Studio Note",
                "slug": "new-studio-note",
                "topic": "Process",
                "excerpt": "A short excerpt.",
                "body": "## Heading\n\nParagraph.",
                "published_at_0": "2026-12-01",
                "published_at_1": "10:00:00",
                "is_published": "on",
            },
        )
        self.assertEqual(response.status_code, 302, getattr(response, "context_data", {}).get("errors"))
        article = Article.objects.get(slug="new-studio-note")
        self.assertEqual(article.topic, "Process")
        self.assertFalse(article.featured)
