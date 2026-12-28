import json
import shutil
import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from gallery.models import GalleryCategory, GalleryImage
from journal.models import Article
from videos.models import Video

from .models import Project, SiteProfile, Skill, SocialLink, unique_slugify
from .testing import MediaTestCase, image_bytes


class SiteProfileTests(TestCase):
    def test_load_creates_and_reuses_singleton(self):
        first = SiteProfile.load()
        second = SiteProfile.load()
        self.assertEqual(first.pk, 1)
        self.assertEqual(second.pk, 1)
        self.assertEqual(SiteProfile.objects.count(), 1)

    def test_save_always_targets_pk_one(self):
        SiteProfile(full_name="First").save()
        SiteProfile(pk=99, full_name="Second").save()
        self.assertEqual(SiteProfile.objects.count(), 1)
        self.assertEqual(SiteProfile.load().full_name, "Second")

    def test_contact_email_returns_empty_string_by_default(self):
        self.assertEqual(SiteProfile.load().contact_email, "")


class UniqueSlugTests(TestCase):
    def test_project_slugs_stay_unique(self):
        first = Project.objects.create(title="Neon Series", summary="One")
        second = Project.objects.create(title="Neon Series", summary="Two")
        self.assertEqual(first.slug, "neon-series")
        self.assertEqual(second.slug, "neon-series-2")

    def test_unique_slugify_falls_back_for_symbol_only_titles(self):
        class Dummy:
            pk = None
            _default_manager = Project.objects

        self.assertEqual(unique_slugify(Dummy(), "!!!"), "item")


class HomeAndProjectViewTests(MediaTestCase):
    def test_home_renders_with_empty_content(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The next render goes here.")
        self.assertContains(response, "The gallery is warming up")

    def test_home_orders_featured_gallery_and_avoids_hero_duplicate(self):
        for index in range(4):
            GalleryImage.objects.create(
                title=f"Frame {index}",
                description="Desc",
                image=SimpleUploadedFile(f"f{index}.jpg", image_bytes(), "image/jpeg"),
                featured=index < 2,
                order=index,
            )

        response = self.client.get(reverse("core:home"))
        payload = response.context["featured_payload"]
        hero = response.context["hero_image"]
        mosaic = list(response.context["mosaic_images"])
        self.assertEqual(len(mosaic), 3)
        self.assertNotIn(hero, mosaic)
        self.assertEqual(hero.title, "Frame 0")
        self.assertEqual(payload[0]["slug"], hero.slug)
        self.assertEqual(len(payload), 4)

        script = (
            response.content.decode()
            .split('<script id="featured-data" type="application/json">')[1]
            .split("</script>")[0]
        )
        self.assertEqual(json.loads(script), payload)
        self.assertEqual(payload[1]["title"], "Frame 1")

    def test_home_shows_featured_projects_skills_socials_and_video(self):
        profile = SiteProfile.load()
        profile.email = "studio@example.com"
        profile.save()
        Skill.objects.create(name="Blender", category="3D", order=1)
        SocialLink.objects.create(platform="github", url="https://github.com/Michaeldjangoer")
        Project.objects.create(title="Featured Build", summary="Summary", featured=True)
        Project.objects.create(title="Hidden Build", summary="Summary", featured=False, is_published=False)
        Video.objects.create(
            title="Reel", youtube_url="https://www.youtube.com/watch?v=aqz-KE-bpKQ", featured=True
        )

        response = self.client.get(reverse("core:home"))
        self.assertContains(response, "Featured Build")
        self.assertNotContains(response, "Hidden Build")
        self.assertContains(response, "Blender")
        self.assertContains(response, "https://github.com/Michaeldjangoer")
        self.assertContains(response, "mailto:studio@example.com")
        self.assertContains(response, "Reel")

    def test_project_list_only_shows_published(self):
        Project.objects.create(title="Live Project", summary="Visible")
        Project.objects.create(title="Draft Project", summary="Hidden", is_published=False)
        response = self.client.get(reverse("core:project_list"))
        self.assertContains(response, "Live Project")
        self.assertNotContains(response, "Draft Project")

    def test_project_detail_renders_markdown_and_hides_drafts(self):
        project = Project.objects.create(
            title="Case Study",
            summary="Short summary",
            description="## Approach\n\n**Bold** thinking.",
            featured=True,
        )
        response = self.client.get(project.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<h2>Approach</h2>", html=True)
        self.assertContains(response, "<strong>Bold</strong>")

        project.is_published = False
        project.save()
        self.assertEqual(self.client.get(project.get_absolute_url()).status_code, 404)

    def test_unknown_page_uses_custom_404(self):
        response = self.client.get("/definitely-not-here/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "404", status_code=404)


class SeedDemoCommandTests(MediaTestCase):
    def setUp(self):
        from core.management.commands import seed_demo as seed_module

        self.seed_module = seed_module
        self.temp_assets = tempfile.mkdtemp(prefix="portfolio-test-assets-")
        self.original_dir = seed_module.DEMO_DIR
        asset_dir = Path(self.temp_assets)
        referenced = {item["file"] for item in seed_module.GALLERY}
        referenced.update(item["cover"] for item in seed_module.PROJECTS)
        referenced.update(item["cover"] for item in seed_module.ARTICLES)
        for name in referenced:
            (asset_dir / name).write_bytes(image_bytes((320, 180), (20, 30, 40)))
        seed_module.DEMO_DIR = asset_dir

    def tearDown(self):
        self.seed_module.DEMO_DIR = self.original_dir
        shutil.rmtree(self.temp_assets, ignore_errors=True)

    def test_seed_demo_populates_content_and_is_idempotent(self):
        call_command("seed_demo", verbosity=0)
        call_command("seed_demo", verbosity=0)

        self.assertEqual(SiteProfile.objects.count(), 1)
        self.assertEqual(GalleryCategory.objects.count(), 4)
        self.assertEqual(GalleryImage.objects.count(), 16)
        self.assertEqual(Project.objects.count(), 3)
        self.assertEqual(Article.objects.count(), 2)
        self.assertEqual(Video.objects.count(), 1)
        self.assertEqual(SocialLink.objects.count(), 5)

        image = GalleryImage.objects.get(slug="ring-light")
        self.assertTrue(image.featured)
        self.assertTrue(image.display_image.name.startswith("gallery/display/"))
        self.assertTrue(image.thumbnail.name.startswith("gallery/thumbnails/"))
        self.assertFalse(image.display_image.name.startswith("gallery/display/gallery/"))
        self.assertFalse(image.display_image.name.startswith("gallery/display/display/"))

        portfolio = Project.objects.get(slug="personal-portfolio")
        self.assertEqual(
            portfolio.repo_url,
            "https://github.com/Michaeldjangoer/personal-portfolio-website",
        )

        self.assertEqual(self.client.get(reverse("core:home")).status_code, 200)
        self.assertEqual(self.client.get(reverse("gallery:index")).status_code, 200)
        self.assertEqual(self.client.get(reverse("journal:list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("videos:list")).status_code, 200)

    def test_seed_demo_reset_replaces_content(self):
        call_command("seed_demo", verbosity=0)
        profile = SiteProfile.load()
        profile.full_name = "Changed"
        profile.save()
        call_command("seed_demo", "--reset", verbosity=0)
        self.assertEqual(GalleryImage.objects.count(), 16)
        self.assertEqual(SiteProfile.load().full_name, "Michael")


class CustomAdminTests(MediaTestCase):
    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser("admin", "admin@example.com", "pass-12345")
        self.client.force_login(self.admin)

    def test_site_profile_changelist_redirects_to_singleton(self):
        response = self.client.get(reverse("admin:core_siteprofile_changelist"))
        profile = SiteProfile.load()
        self.assertRedirects(response, reverse("admin:core_siteprofile_change", args=[profile.pk]))

    def test_admin_index_loads_with_custom_branding(self):
        response = self.client.get(reverse("admin:index"))
        self.assertContains(response, "Portfolio Studio")
