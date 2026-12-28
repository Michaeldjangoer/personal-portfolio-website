from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from core.testing import MediaTestCase, image_bytes

from .models import Video, extract_youtube_id


class YouTubeParsingTests(TestCase):
    def test_common_youtube_url_formats(self):
        video_id = "aqz-KE-bpKQ"
        urls = [
            f"https://www.youtube.com/watch?v={video_id}",
            f"https://youtube.com/watch?v={video_id}&t=42s",
            f"https://m.youtube.com/watch?v={video_id}",
            f"https://music.youtube.com/watch?v={video_id}",
            f"https://youtu.be/{video_id}",
            f"https://youtu.be/{video_id}?si=abc123",
            f"https://www.youtube.com/embed/{video_id}",
            f"https://www.youtube-nocookie.com/embed/{video_id}?rel=0",
            f"https://www.youtube.com/shorts/{video_id}",
            f"https://www.youtube.com/live/{video_id}",
            f"https://www.youtube.com/v/{video_id}",
            f"youtube.com/watch?v={video_id}",
            f"  https://www.youtube.com/watch?v={video_id}  ",
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(extract_youtube_id(url), video_id)

    def test_invalid_or_non_youtube_urls_return_empty_string(self):
        for url in (
            "",
            None,
            "https://vimeo.com/123456",
            "https://www.youtube.com/watch?v=too-short",
            "https://www.youtube.com/watch?v=has spaces",
            "https://www.youtube.com/channel/UC1234567890",
            "https://notyoutube.com/watch?v=aqz-KE-bpKQ",
            "not a url at all",
        ):
            with self.subTest(url=url):
                self.assertEqual(extract_youtube_id(url), "")


class VideoModelTests(MediaTestCase):
    def youtube(self, url="https://www.youtube.com/watch?v=aqz-KE-bpKQ", **extra):
        return Video(title="Reel", source_type=Video.SourceType.YOUTUBE, youtube_url=url, **extra)

    def test_slug_is_generated_and_unique(self):
        first = Video.objects.create(title="Studio Reel", youtube_url="https://youtu.be/aqz-KE-bpKQ")
        second = Video.objects.create(title="Studio Reel", youtube_url="https://youtu.be/aqz-KE-bpKQ")
        self.assertEqual(first.slug, "studio-reel")
        self.assertEqual(second.slug, "studio-reel-2")

    def test_embed_url_uses_privacy_enhanced_domain(self):
        video = self.youtube("https://youtu.be/aqz-KE-bpKQ")
        self.assertEqual(video.youtube_id, "aqz-KE-bpKQ")
        self.assertEqual(
            video.embed_url,
            "https://www.youtube-nocookie.com/embed/aqz-KE-bpKQ?rel=0&modestbranding=1",
        )
        self.assertEqual(video.thumbnail_url, "https://i.ytimg.com/vi/aqz-KE-bpKQ/hqdefault.jpg")
        self.assertFalse(video.is_upload)

    def test_youtube_video_requires_valid_url(self):
        for url in ("", "https://vimeo.com/123"):
            with self.subTest(url=url):
                video = self.youtube(url)
                with self.assertRaises(ValidationError) as caught:
                    video.full_clean()
                self.assertIn("youtube_url", caught.exception.message_dict)

    def test_youtube_video_rejects_uploaded_file(self):
        video = self.youtube()
        video.video_file = SimpleUploadedFile("clip.mp4", b"not really a video", "video/mp4")
        with self.assertRaises(ValidationError) as caught:
            video.full_clean()
        self.assertIn("video_file", caught.exception.message_dict)

    def test_valid_youtube_video_passes_full_clean(self):
        self.youtube().full_clean()

    def test_upload_video_validation(self):
        missing = Video(title="Upload", source_type=Video.SourceType.UPLOAD)
        with self.assertRaises(ValidationError) as caught:
            missing.full_clean()
        self.assertIn("video_file", caught.exception.message_dict)

        bad_extension = Video(
            title="Upload",
            source_type=Video.SourceType.UPLOAD,
            video_file=SimpleUploadedFile("clip.avi", b"data", "video/x-msvideo"),
        )
        with self.assertRaises(ValidationError) as caught:
            bad_extension.full_clean()
        self.assertIn("video_file", caught.exception.message_dict)

        both = Video(
            title="Upload",
            source_type=Video.SourceType.UPLOAD,
            youtube_url="https://youtu.be/aqz-KE-bpKQ",
            video_file=SimpleUploadedFile("clip.mp4", b"data", "video/mp4"),
        )
        with self.assertRaises(ValidationError) as caught:
            both.full_clean()
        self.assertIn("youtube_url", caught.exception.message_dict)

    def test_valid_uploaded_video_passes_and_uses_poster(self):
        video = Video(
            title="Upload",
            source_type=Video.SourceType.UPLOAD,
            video_file=SimpleUploadedFile("clip.webm", b"data", "video/webm"),
        )
        video.full_clean()
        self.assertTrue(video.is_upload)
        self.assertEqual(video.embed_url, "")
        self.assertEqual(video.thumbnail_url, "")

        video.poster = SimpleUploadedFile("poster.jpg", image_bytes(), "image/jpeg")
        video.save()
        self.assertTrue(video.thumbnail_url.startswith("/media/"))
        self.assertIn("poster", video.thumbnail_url)


class VideoViewTests(MediaTestCase):
    def setUp(self):
        self.youtube = Video.objects.create(
            title="Featured Reel",
            description="A public sample video.",
            youtube_url="https://www.youtube.com/watch?v=aqz-KE-bpKQ",
            featured=True,
        )
        self.upload = Video.objects.create(
            title="Uploaded Clip",
            source_type=Video.SourceType.UPLOAD,
            video_file=SimpleUploadedFile("clip.mp4", b"data", "video/mp4"),
            order=2,
        )
        self.draft = Video.objects.create(
            title="Draft Reel",
            youtube_url="https://youtu.be/aqz-KE-bpKQ",
            is_published=False,
        )

    def test_list_shows_published_videos_only(self):
        response = self.client.get(reverse("videos:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Featured Reel")
        self.assertContains(response, "Uploaded Clip")
        self.assertNotContains(response, "Draft Reel")

    def test_youtube_detail_embeds_iframe(self):
        response = self.client.get(self.youtube.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "https://www.youtube-nocookie.com/embed/aqz-KE-bpKQ?rel=0&amp;modestbranding=1",
        )
        self.assertContains(response, "Open on YouTube")
        self.assertContains(response, "More videos")

    def test_uploaded_detail_renders_video_tag(self):
        response = self.client.get(self.upload.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<video controls", html=False)
        self.assertContains(response, "<source")
        self.assertNotContains(response, "<iframe")

    def test_draft_detail_returns_404(self):
        self.assertEqual(self.client.get(self.draft.get_absolute_url()).status_code, 404)


class VideoAdminTests(MediaTestCase):
    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser("admin", "admin@example.com", "pass-12345")
        self.client.force_login(self.admin)

    def test_admin_pages_load(self):
        video = Video.objects.create(title="V", youtube_url="https://youtu.be/aqz-KE-bpKQ")
        for url in (
            reverse("admin:videos_video_changelist"),
            reverse("admin:videos_video_add"),
            reverse("admin:videos_video_change", args=[video.pk]),
        ):
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_youtube_video_can_be_created_through_admin(self):
        response = self.client.post(
            reverse("admin:videos_video_add"),
            {
                "title": "Admin Reel",
                "slug": "admin-reel",
                "description": "Added from admin.",
                "source_type": Video.SourceType.YOUTUBE,
                "youtube_url": "https://youtu.be/aqz-KE-bpKQ",
                "order": "0",
                "published_at_0": "2026-12-01",
                "published_at_1": "10:00:00",
                "featured": "on",
                "is_published": "on",
            },
        )
        self.assertEqual(response.status_code, 302, getattr(response, "context_data", {}).get("errors"))
        video = Video.objects.get(slug="admin-reel")
        self.assertEqual(video.youtube_id, "aqz-KE-bpKQ")
        self.assertTrue(video.featured)

    def test_admin_rejects_invalid_youtube_url(self):
        response = self.client.post(
            reverse("admin:videos_video_add"),
            {
                "title": "Bad Reel",
                "slug": "bad-reel",
                "description": "",
                "source_type": Video.SourceType.YOUTUBE,
                "youtube_url": "https://vimeo.com/12345",
                "order": "0",
                "published_at_0": "2026-12-01",
                "published_at_1": "10:00:00",
                "is_published": "on",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Video.objects.filter(slug="bad-reel").exists())
