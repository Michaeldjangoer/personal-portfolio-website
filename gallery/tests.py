import json
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from core.testing import MediaTestCase, image_bytes

from .models import FIELD_COLOR, GalleryCategory, GalleryImage


def upload(name="render.jpg", size=(2400, 1600), color=(36, 56, 255), image_format="JPEG", mode="RGB"):
    return SimpleUploadedFile(
        name, image_bytes(size=size, color=color, image_format=image_format, mode=mode), content_type="image/*"
    )


class GalleryModelTests(MediaTestCase):
    def test_category_slugs_are_generated_and_names_stay_unique(self):
        first = GalleryCategory.objects.create(name="Studio Renders")
        second = GalleryCategory.objects.create(name="Details & Close-ups")
        self.assertEqual(first.slug, "studio-renders")
        self.assertEqual(second.slug, "details-close-ups")
        with self.assertRaises(IntegrityError):
            GalleryCategory.objects.create(name="Studio Renders")

    def test_image_save_generates_webp_renditions_and_keeps_original(self):
        item = GalleryImage.objects.create(
            title="Blue Hour",
            description="A studio test.",
            image=upload(size=(2400, 1600)),
        )

        self.assertTrue(item.image.name.startswith("gallery/originals/"))
        self.assertTrue(item.image.name.endswith(".jpg"))
        self.assertTrue(item.display_image.name.startswith("gallery/display/"))
        self.assertTrue(item.thumbnail.name.startswith("gallery/thumbnails/"))
        self.assertTrue(item.display_image.name.endswith(".webp"))
        self.assertTrue(item.thumbnail.name.endswith(".webp"))
        self.assertEqual((item.width, item.height), (1800, 1200))
        self.assertEqual(item.slug, "blue-hour")

        display_path = Path(item.display_image.path)
        thumb_path = Path(item.thumbnail.path)
        self.assertTrue(display_path.exists())
        self.assertTrue(thumb_path.exists())
        with Image.open(display_path) as display:
            self.assertEqual(display.format, "WEBP")
            self.assertEqual(display.size, (1800, 1200))
        with Image.open(thumb_path) as thumb:
            self.assertEqual(thumb.format, "WEBP")
            self.assertEqual(thumb.size, (800, 533))

    def test_small_images_are_not_upscaled(self):
        item = GalleryImage.objects.create(
            title="Small Study", description="Tiny.", image=upload(size=(640, 480))
        )
        self.assertEqual((item.width, item.height), (640, 480))
        with Image.open(item.display_image.path) as display:
            self.assertEqual(display.size, (640, 480))
        with Image.open(item.thumbnail.path) as thumb:
            self.assertEqual(thumb.size, (640, 480))

    def test_transparent_uploads_are_flattened_onto_the_field_color(self):
        item = GalleryImage.objects.create(
            title="Transparent Cutout",
            description="Alpha test.",
            image=upload(name="cutout.png", size=(300, 200), color=(0, 0, 0, 0), image_format="PNG", mode="RGBA"),
        )
        with Image.open(item.display_image.path) as display:
            self.assertEqual(display.mode, "RGB")
            pixel = display.convert("RGB").getpixel((150, 100))
        for channel, expected in zip(pixel, FIELD_COLOR):
            self.assertAlmostEqual(channel, expected, delta=8)

    def test_replacing_the_image_removes_previous_files(self):
        item = GalleryImage.objects.create(
            title="Replace Me", description="First upload.", image=upload(size=(900, 600))
        )
        old_paths = [Path(item.image.path), Path(item.display_image.path), Path(item.thumbnail.path)]
        for path in old_paths:
            self.assertTrue(path.exists())

        item.image = upload(name="second.jpg", size=(900, 600), color=(223, 242, 91))
        item.save()
        new_paths = [Path(item.image.path), Path(item.display_image.path), Path(item.thumbnail.path)]
        for old, new in zip(old_paths, new_paths):
            self.assertFalse(old.exists())
            self.assertTrue(new.exists())
            self.assertNotEqual(old, new)

    def test_deleting_an_image_removes_its_files(self):
        item = GalleryImage.objects.create(
            title="Delete Me", description="Cleanup test.", image=upload(size=(900, 600))
        )
        paths = [Path(item.image.path), Path(item.display_image.path), Path(item.thumbnail.path)]
        item.delete()
        for path in paths:
            self.assertFalse(path.exists())

    def test_lightbox_payload_contains_display_data(self):
        category = GalleryCategory.objects.create(name="Details")
        item = GalleryImage.objects.create(
            title="Signal Eyes",
            description="Front fascia.",
            category=category,
            software="Blender",
            alt_text="Front of a blue car.",
            image=upload(size=(1200, 800)),
        )
        payload = item.as_lightbox_payload()
        self.assertEqual(payload["slug"], item.slug)
        self.assertEqual(payload["title"], "Signal Eyes")
        self.assertEqual(payload["category"], "Details")
        self.assertEqual(payload["software"], "Blender")
        self.assertEqual(payload["src"], item.display.url)
        self.assertEqual((payload["width"], payload["height"]), (1200, 800))
        self.assertEqual(payload["alt"], "Front of a blue car.")
        self.assertEqual(payload["url"], f"/gallery/?frame={item.slug}")


class GalleryViewTests(MediaTestCase):
    def setUp(self):
        self.exterior = GalleryCategory.objects.create(name="Exterior", order=1)
        self.details = GalleryCategory.objects.create(name="Details", order=2)
        self.empty_category = GalleryCategory.objects.create(name="Empty", order=3)
        self.published = GalleryImage.objects.create(
            title="Ring Light", description="Wide shot.", category=self.exterior, image=upload(size=(1200, 800)), order=1
        )
        self.second = GalleryImage.objects.create(
            title="Cockpit Glow", description="Interior.", category=self.details, image=upload(size=(1200, 800)), order=2
        )
        self.hidden = GalleryImage.objects.create(
            title="Hidden Frame", description="Draft.", category=self.details, image=upload(size=(1200, 800)), is_published=False
        )

    def test_gallery_shows_only_published_images_with_category_counts(self):
        response = self.client.get(reverse("gallery:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ring Light")
        self.assertContains(response, "Cockpit Glow")
        self.assertNotContains(response, "Hidden Frame")
        categories = list(response.context["categories"])
        self.assertEqual([category.name for category in categories], ["Exterior", "Details"])
        self.assertEqual(categories[0].published_count, 1)
        self.assertEqual(categories[1].published_count, 1)

    def test_gallery_payload_matches_visible_images(self):
        response = self.client.get(reverse("gallery:index"))
        payload = response.context["gallery_payload"]
        self.assertEqual([item["slug"] for item in payload], [self.published.slug, self.second.slug])
        raw = response.content.decode()
        self.assertIn('id="gallery-data"', raw)

    def test_gallery_accepts_category_and_frame_parameters(self):
        response = self.client.get(reverse("gallery:index"), {"category": "details", "frame": "ring-light"})
        self.assertEqual(response.context["initial_category"], "details")
        self.assertEqual(response.context["initial_frame"], "ring-light")
        self.assertContains(response, 'data-initial-category="details"', html=False)

    def test_gallery_empty_state_links_to_bulk_upload(self):
        GalleryImage.objects.all().delete()
        response = self.client.get(reverse("gallery:index"))
        self.assertContains(response, "No frames published yet")
        self.assertContains(response, reverse("admin:gallery_galleryimage_bulk_upload"))


class GalleryAdminTests(MediaTestCase):
    def setUp(self):
        User = get_user_model()
        self.admin_user = User.objects.create_superuser("admin", "admin@example.com", "pass-12345")
        self.client.force_login(self.admin_user)
        self.category = GalleryCategory.objects.create(name="Exterior")
        self.bulk_url = reverse("admin:gallery_galleryimage_bulk_upload")
        self.changelist_url = reverse("admin:gallery_galleryimage_changelist")

    def bulk_post_data(self, rows, total=4):
        data = {
            "form-TOTAL_FORMS": str(total),
            "form-INITIAL_FORMS": "0",
            "form-MIN_NUM_FORMS": "0",
            "form-MAX_NUM_FORMS": "1000",
        }
        for index in range(total):
            data.update(
                {
                    f"form-{index}-id": "",
                    f"form-{index}-title": "",
                    f"form-{index}-description": "",
                    f"form-{index}-category": "",
                    f"form-{index}-alt_text": "",
                }
            )
        for index, (title, description) in enumerate(rows):
            data[f"form-{index}-title"] = title
            data[f"form-{index}-description"] = description
        return data

    def test_changelist_links_to_bulk_upload(self):
        response = self.client.get(self.changelist_url)
        self.assertContains(response, self.bulk_url)
        self.assertContains(response, "Upload multiple images")

    def test_bulk_upload_page_renders(self):
        response = self.client.get(self.bulk_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="bulk-file-picker"', html=False)
        self.assertContains(response, 'id="empty-row-template"', html=False)
        self.assertContains(response, "form-TOTAL_FORMS")

    def test_bulk_upload_saves_filled_rows_and_ignores_empty_ones(self):
        data = self.bulk_post_data([("First Frame", "First description."), ("Second Frame", "Second description.")])
        files = {
            "form-0-image": upload("first.jpg", size=(1200, 800)),
            "form-1-image": upload("second.jpg", size=(1200, 800), color=(223, 242, 91)),
        }
        response = self.client.post(
            self.bulk_url, {**data, "form-0-category": self.category.pk, **files}
        )

        self.assertRedirects(response, self.changelist_url)
        self.assertEqual(GalleryImage.objects.count(), 2)
        first = GalleryImage.objects.get(title="First Frame")
        self.assertEqual(first.category, self.category)
        self.assertEqual(first.description, "First description.")
        self.assertTrue(first.display_image.name.endswith(".webp"))
        self.assertTrue(Path(first.display_image.path).exists())
        self.assertTrue(all(image.is_published for image in GalleryImage.objects.all()))

    def test_bulk_upload_rejects_row_missing_description(self):
        data = self.bulk_post_data([("Only A Title", "")])
        files = {"form-0-image": upload("first.jpg", size=(800, 600))}
        response = self.client.post(self.bulk_url, {**data, **files})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Add a short description for this image.")
        self.assertEqual(GalleryImage.objects.count(), 0)

    def test_bulk_upload_rejects_row_with_description_but_no_image(self):
        data = self.bulk_post_data([("", "Description only.")])
        response = self.client.post(self.bulk_url, data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Choose an image file for this row.")
        self.assertEqual(GalleryImage.objects.count(), 0)

    def test_bulk_upload_requires_admin_login(self):
        self.client.logout()
        response = self.client.get(self.bulk_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response["Location"])

    def test_single_image_admin_save_generates_renditions(self):
        response = self.client.post(
            reverse("admin:gallery_galleryimage_add"),
            {
                "title": "Admin Upload",
                "slug": "admin-upload",
                "description": "Saved from the standard change form.",
                "category": self.category.pk,
                "image": upload("admin-upload.jpg", size=(2000, 1000)),
                "alt_text": "",
                "software": "",
                "order": "0",
                "is_published": "on",
            },
        )
        self.assertEqual(response.status_code, 302, getattr(response, "context_data", {}))
        item = GalleryImage.objects.get(title="Admin Upload")
        self.assertEqual((item.width, item.height), (1800, 900))
        self.assertTrue(item.thumbnail.name.endswith(".webp"))
