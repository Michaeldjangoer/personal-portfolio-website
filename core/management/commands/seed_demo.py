"""Populate the site with starter content so every page can be reviewed.

The text, projects, social links, and video entry are synthetic placeholders.
The gallery pictures are the sample renders described in
``static/img/demo/PROVENANCE.md``. Replace everything from Django admin.

Usage:
    python manage.py seed_demo          # add anything that is missing
    python manage.py seed_demo --reset  # wipe portfolio content and reseed
"""

from datetime import datetime, timezone as dt_timezone
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import Project, SiteProfile, Skill, SocialLink
from gallery.models import GalleryCategory, GalleryImage
from journal.models import Article
from videos.models import Video

DEMO_DIR = Path(settings.BASE_DIR) / "static" / "img" / "demo"


def demo_bytes(filename):
    path = DEMO_DIR / filename
    if not path.exists():
        raise FileNotFoundError(
            f"Missing demo asset {path}. Restore static/img/demo/ before seeding."
        )
    return path.read_bytes()


def publish_date(year, month, day, hour=10):
    return datetime(year, month, day, hour, 0, tzinfo=dt_timezone.utc)


CATEGORIES = [
    ("Exterior", "exterior", "Finished studio renders of the roadster in its night set.", 1),
    ("Details", "details", "Close-ups of cabin, cockpit, and lighting details.", 2),
    ("Look development", "look-development", "Clay blockouts, material tests, and viewport passes.", 3),
    ("Behind the scenes", "behind-the-scenes", "Lighting setups and process captures.", 4),
]

GALLERY = [
    {
        "file": "blue-hour-duo.jpg",
        "title": "Blue Hour Duo",
        "slug": "blue-hour-duo",
        "category": "exterior",
        "description": (
            "A cobalt roadster and its graphite twin share a dark studio floor beneath a "
            "wall of cyan ring lights. The opening frame for the neon series."
        ),
        "alt": "A blue concept roadster and a graphite variant parked in a dark studio under glowing cyan ring lights.",
        "software": "Blender, Cycles",
        "featured": True,
        "order": 1,
    },
    {
        "file": "apex-study.jpg",
        "title": "Apex Study",
        "slug": "apex-study",
        "category": "exterior",
        "description": (
            "A raised three-quarter view that shows the full body line, from the split hood "
            "intakes to the tapered rear deck, with the halo rigs waiting in the background."
        ),
        "alt": "High three-quarter view of the blue roadster with neon ring lights around it.",
        "software": "Blender, Cycles",
        "featured": True,
        "order": 2,
    },
    {
        "file": "ring-light.jpg",
        "title": "Ring Light",
        "slug": "ring-light",
        "category": "exterior",
        "description": (
            "The wide beauty shot: the roadster parked beneath a row of halo fixtures whose "
            "circles echo the motifs in the fascia and cockpit."
        ),
        "alt": "Wide studio view of the blue roadster with a row of glowing cyan ring lights behind it.",
        "software": "Blender, Cycles",
        "featured": True,
        "order": 3,
    },
    {
        "file": "liquid-blue.jpg",
        "title": "Liquid Blue",
        "slug": "liquid-blue",
        "category": "exterior",
        "description": (
            "A rear three-quarter study of the glossy blue paint and open cockpit. Cyan "
            "accents on the wheels and trim pick out the silhouette against the black floor."
        ),
        "alt": "Rear three-quarter view of the blue roadster showing its glossy paint and open cockpit.",
        "software": "Blender, Cycles",
        "order": 4,
    },
    {
        "file": "night-runner.jpg",
        "title": "Night Runner",
        "slug": "night-runner",
        "category": "exterior",
        "description": (
            "A low side profile under the ring lights, with the red tail lamp spilling "
            "color across the studio floor."
        ),
        "alt": "Side profile of the blue roadster in a dark studio with a red glow from the tail lamp.",
        "software": "Blender, Cycles",
        "order": 5,
    },
    {
        "file": "overhead.jpg",
        "title": "Overhead",
        "slug": "overhead",
        "category": "exterior",
        "description": (
            "A top-down view looking past the seats into the glowing dashboard, with the "
            "halo rigs lining the right edge of the frame."
        ),
        "alt": "Top-down view of the blue roadster cockpit lit by cyan instrument glow.",
        "software": "Blender, Cycles",
        "order": 6,
    },
    {
        "file": "after-hours.jpg",
        "title": "After Hours",
        "slug": "after-hours",
        "category": "exterior",
        "description": (
            "A rear-angle pairing of the graphite and blue variants, lit against the "
            "studio's black floor and the cyan ring wall."
        ),
        "alt": "Rear three-quarter view of a graphite roadster beside a blue one under ring lights.",
        "software": "Blender, Cycles",
        "order": 7,
    },
    {
        "file": "ink-and-ember.jpg",
        "title": "Ink & Ember",
        "slug": "ink-and-ember",
        "category": "details",
        "description": (
            "A close study of the graphite variant's sculpted rear deck and ribbed tail "
            "lamp glowing red in the dark."
        ),
        "alt": "Close-up of a graphite roadster's rear deck with a glowing red ribbed tail lamp.",
        "software": "Blender, Cycles",
        "order": 8,
    },
    {
        "file": "signal-eyes.jpg",
        "title": "Signal Eyes",
        "slug": "signal-eyes",
        "category": "details",
        "description": (
            "Front fascia portrait: twin neon chevron lamps flank the grille while the "
            "halo rings glow behind the open cockpit."
        ),
        "alt": "Front view of the blue roadster with bright cyan chevron lights on both sides.",
        "software": "Blender, Cycles",
        "order": 9,
    },
    {
        "file": "cabin-study.jpg",
        "title": "Cabin Study",
        "slug": "cabin-study",
        "category": "details",
        "description": (
            "Inside the open cockpit, patterned seats and a blue-lit door card show the "
            "materials work behind the exterior renders."
        ),
        "alt": "Close-up of the roadster's cabin with patterned seats and blue accent lighting.",
        "software": "Blender, Cycles",
        "order": 10,
    },
    {
        "file": "cockpit-glow.jpg",
        "title": "Cockpit Glow",
        "slug": "cockpit-glow",
        "category": "details",
        "description": (
            "A close-up over the steering nacelle, where the instrument cluster glows "
            "electric cyan through the glass."
        ),
        "alt": "Close-up of the dashboard and steering wheel with cyan illuminated instruments.",
        "software": "Blender, Cycles",
        "order": 11,
    },
    {
        "file": "clay-blockout.jpg",
        "title": "Clay Blockout",
        "slug": "clay-blockout",
        "category": "look-development",
        "description": (
            "The roadster blocked out as a uniform grey clay model against the crimson "
            "scene backdrop, an early pass for judging proportions before paint and lighting."
        ),
        "alt": "Blender viewport showing an unpainted grey clay model of the roadster on a dark red background.",
        "software": "Blender",
        "order": 12,
    },
    {
        "file": "motor-pass.jpg",
        "title": "Motor Pass",
        "slug": "motor-pass",
        "category": "look-development",
        "description": (
            "The blue variant on the crimson backdrop with a glowing red tail lamp, "
            "captured straight from the viewport during a material and lighting test."
        ),
        "alt": "Blender viewport showing the blue roadster with a red tail lamp on a dark red background.",
        "software": "Blender",
        "order": 13,
    },
    {
        "file": "blueprint-top.jpg",
        "title": "Blueprint Top",
        "slug": "blueprint-top",
        "category": "look-development",
        "description": (
            "A straight-down view of the body shell, wheels, and cabin in the viewport, "
            "useful for checking symmetry and the width of the rear haunches."
        ),
        "alt": "Top-down Blender viewport view of the roadster with a partly transparent body shell.",
        "software": "Blender",
        "order": 14,
    },
    {
        "file": "fender-reflection.jpg",
        "title": "Fender Reflection",
        "slug": "fender-reflection",
        "category": "behind-the-scenes",
        "description": (
            "A macro viewport capture across the fender and wheel arch, where blue paint "
            "and chrome catch the studio highlights."
        ),
        "alt": "Macro viewport close-up of the blue fender, wheel arch, and mirror with cyan reflections.",
        "software": "Blender",
        "order": 15,
    },
    {
        "file": "lighting-rig.jpg",
        "title": "Lighting Rig",
        "slug": "lighting-rig",
        "category": "behind-the-scenes",
        "description": (
            "The full studio set from the side: a row of frame-mounted halo lights aimed "
            "at the car beneath an overhead softbox."
        ),
        "alt": "Wide behind-the-scenes view of the dark studio with ring lights on stands facing the blue car.",
        "software": "Blender, Cycles",
        "order": 16,
    },
]

SKILLS = [
    ("Blender", "3D & Visualization", "Modeling, lighting, look development", 1),
    ("Cycles", "3D & Visualization", "Production rendering", 2),
    ("Look development", "3D & Visualization", "Materials, shaders, light", 3),
    ("Compositing", "3D & Visualization", "Grade, glow, atmosphere", 4),
    ("Visual direction", "Design", "Mood, framing, sequence", 1),
    ("Interface & layout", "Design", "Clear, responsive pages", 2),
    ("Typography", "Design", "Type systems that hold up", 3),
    ("Django & Python", "Development", "Content models and admin tools", 1),
    ("HTML & CSS", "Development", "Design systems, layout, motion", 2),
    ("JavaScript", "Development", "Interactions without the bloat", 3),
]

SOCIALS = [
    ("github", "GitHub", "https://github.com/Michaeldjangoer", 1),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/", 2),
    ("instagram", "Instagram", "https://www.instagram.com/", 3),
    ("artstation", "ArtStation", "https://www.artstation.com/", 4),
    ("youtube", "YouTube", "https://www.youtube.com/", 5),
]

PROJECTS = [
    {
        "title": "Personal Portfolio",
        "slug": "personal-portfolio",
        "summary": (
            "This site: a Django-powered portfolio and studio journal with a "
            "responsive render gallery, Markdown articles, and a film section."
        ),
        "description": (
            "A local-first Django 5 portfolio built to be run and edited by one person.\n\n"
            "## What it does\n\n"
            "- **Gallery** with automatic WebP display and thumbnail renditions, category "
            "filters, a keyboard-friendly lightbox, and shareable `?frame=` links.\n"
            "- **Bulk upload** in Django admin: pick or drop several renders, then give "
            "each one a title and short description.\n"
            "- **Journal** with Markdown bodies and reading-time estimates.\n"
            "- **Videos** from YouTube links or uploaded files.\n"
            "- **Projects and skills** managed from the same admin.\n\n"
            "The design system, tokens, and accessibility rules are documented in "
            "`DESIGN.md`, and setup steps live in `README.md`.\n\n"
            "> Everything on the public site can be changed from Django admin, including "
            "the hero headline and the copy in this project."
        ),
        "cover": "ring-light.jpg",
        "stack": "Django, Pillow, Markdown, Vanilla CSS & JS",
        "repo_url": "https://github.com/Michaeldjangoer/personal-portfolio-website",
        "live_url": "/",
        "live_label": "Open homepage",
        "featured": True,
        "order": 1,
    },
    {
        "title": "Roadster Concept — Neon Series",
        "slug": "roadster-concept-neon-series",
        "summary": (
            "A night-studio render series built around a single idea: a blue open-top "
            "roadster lit by rings of cyan light."
        ),
        "description": (
            "The Neon Series explores one car, one room, and one palette. Instead of "
            "spreading the set across many locations, the camera stays in a dark studio "
            "and the lighting does the storytelling.\n\n"
            "## Approach\n\n"
            "1. **Block out proportions in clay.** A neutral grey model on a contrasting "
            "backdrop makes stance and volume easy to judge before any paint is applied.\n"
            "2. **Design the light, not just the car.** Ring fixtures on stands act as "
            "both key lights and shapes in the frame, echoing the circular motifs inside "
            "the cockpit.\n"
            "3. **Keep the palette tight.** Deep cobalt, graphite, cyan, and a single "
            "red accent for the tail lamps.\n"
            "4. **Cut between scales.** Wide beauty shots sit next to macro details of "
            "the fender, seats, and dashboard so the set reads as a designed space.\n\n"
            "## Frames from the series\n\n"
            "Start with *Blue Hour Duo* in the gallery, then compare it with the clay "
            "blockout to see how far the look moved during look development."
        ),
        "cover": "blue-hour-duo.jpg",
        "stack": "Blender, Cycles, Look Development",
        "featured": True,
        "order": 2,
    },
    {
        "title": "Render Studies",
        "slug": "render-studies",
        "summary": (
            "A running sketchbook of lighting, material, and camera tests kept alongside "
            "larger projects."
        ),
        "description": (
            "Render Studies is where quick experiments live: a new paint shader, a "
            "different lens, an idea for a light rig.\n\n"
            "## What gets tested\n\n"
            "- **Paint and gloss:** how far reflections can be pushed before the form "
            "stops reading.\n"
            "- **Glow and bloom:** instrument lighting that feels luminous without "
            "washing out the dashboard.\n"
            "- **Camera angles:** overhead, low profile, and macro views that later "
            "feed into the main series.\n\n"
            "This is placeholder project text. Replace it in Django admin with your own "
            "work, or delete the project when it no longer fits."
        ),
        "cover": "cockpit-glow.jpg",
        "stack": "Blender, Cycles, Compositing",
        "featured": True,
        "order": 3,
    },
]

ARTICLES = [
    {
        "title": "Lighting a night studio: halo rigs and wet-look paint",
        "slug": "lighting-a-night-studio",
        "topic": "Lighting",
        "excerpt": (
            "How a dark room, a row of cyan halo fixtures, and one large softbox turn "
            "blue paint into the main character of the frame."
        ),
        "cover": "ring-light.jpg",
        "featured": True,
        "published_at": publish_date(2026, 11, 18),
        "body": (
            "The roadster series lives or dies on one idea: **blue paint is only as "
            "good as the light it reflects.** In a bright room it reads as a flat color. "
            "In a dark studio, every highlight becomes a drawing line.\n\n"
            "## Start with a black room\n\n"
            "The first pass was lit like a product shot: bright, even, safe. It was also "
            "boring. Turning the room down and letting the environment fall almost to "
            "black did two things at once. It made the cyan lights read as *light* rather "
            "than decoration, and it let the glossy paint carry most of the image.\n\n"
            "## Three layers of light\n\n"
            "1. **Halo rings on stands.** A row of circular fixtures sits behind and "
            "beside the car. They work as key lights on the rear haunches and as graphic "
            "circles that echo the instrument cluster inside the cabin.\n"
            "2. **One big overhead softbox.** A single broad source gives the hood and "
            "windshield a long, clean gradient without adding more specular noise.\n"
            "3. **Practical details.** The chevron lamps in the fascia and the ribbed tail "
            "lamp are emission materials, so they keep glowing even where the key light "
            "does not reach.\n\n"
            "> A night studio is not about darkness. It is about deciding which edges "
            "the viewer gets to see.\n\n"
            "## What I would change next\n\n"
            "The graphite variant still needs its own lighting pass. The current setup "
            "flatters blue, where bright reflections separate the forms, but on dark grey "
            "the same rig makes the body read as one shape. A thin rim light along the "
            "rear deck should fix it.\n\n"
            "This article is sample content written for the starter site. Replace it with "
            "your own notes from Django admin."
        ),
    },
    {
        "title": "From clay blockout to cyan glow: shaping a roadster",
        "slug": "from-clay-blockout-to-cyan-glow",
        "topic": "Process",
        "excerpt": (
            "Why every look-development pass starts with an unpainted clay model on a "
            "crimson backdrop, and what changes once the paint goes on."
        ),
        "cover": "clay-blockout.jpg",
        "featured": False,
        "published_at": publish_date(2026, 11, 8),
        "body": (
            "Before the roadster was blue, it was grey. The clay blockout lives on a "
            "crimson world with none of the final studio lights, and that is exactly the "
            "point.\n\n"
            "## Judge the shape first\n\n"
            "Color and reflections are persuasive. They can make a weak silhouette look "
            "finished for a few seconds, which is long enough to hide a problem until it "
            "is expensive to fix. A neutral clay shader removes that crutch. If the stance "
            "and the wheel arches still read, the model is ready for paint.\n\n"
            "## Then add one material at a time\n\n"
            "- **Paint.** Cobalt with a clear coat, tuned so highlights stay tight at the "
            "shoulder line.\n"
            "- **Glass.** A dark tint so the cockpit stays readable from outside while the "
            "instruments still glow through it.\n"
            "- **Emissives.** Chevron lights up front, the ribbed tail lamp at the back, "
            "and a quiet cyan glow inside.\n\n"
            "## Move the camera, keep the set\n\n"
            "The final studio never changed between beauty shots. What changed was the "
            "distance: a wide frame for the whole car, then macro passes across the "
            "fender, the seats, and the dashboard. Those close-ups are where the look "
            "development actually shows.\n\n"
            "This article is sample content written for the starter site. Replace it with "
            "your own notes from Django admin."
        ),
    },
]

VIDEO = {
    "title": "Big Buck Bunny — 4K sample reel",
    "slug": "big-buck-bunny-4k-sample-reel",
    "description": (
        "Placeholder entry so the video section is populated. It embeds a public "
        "YouTube video; replace the link with your own film or upload an MP4, WebM, "
        "or MOV file in Django admin."
    ),
    "youtube_url": "https://www.youtube.com/watch?v=aqz-KE-bpKQ",
}


class Command(BaseCommand):
    help = "Seed the portfolio with starter content and sample renders."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete existing portfolio content before seeding again.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            for model in (GalleryImage, GalleryCategory, Article, Video, Project, Skill, SocialLink, SiteProfile):
                model.objects.all().delete()
            self.stdout.write(self.style.WARNING("Cleared existing portfolio content."))

        profile = SiteProfile.objects.filter(pk=1).first() or SiteProfile(pk=1)
        profile.full_name = "Michael"
        profile.brand_mark = "3D"
        profile.role = "3D Artist & Developer"
        profile.hero_title = "Worlds,\nrendered with intent."
        profile.hero_intro = (
            "I'm Michael, a 3D artist and developer. I shape light, form, and motion "
            "into frames that feel tangible, then build the places that show them off."
        )
        profile.about_title = "I'm Michael. I make digital space feel tangible."
        profile.about_body = (
            "I work where visual craft meets technical curiosity. My process moves "
            "between modeling, lighting, and look development, and the code that helps "
            "an idea reach the screen.\n\n"
            "This site is both a portfolio and a working studio: a home for renders, "
            "motion studies, and notes from projects in progress. When I'm not refining "
            "a frame, I'm usually taking things apart to see how they're made."
        )
        profile.location = "Working worldwide"
        profile.availability = "Open to collaborations"
        profile.email = "hello@example.com"
        profile.contact_heading = "Have a world in mind? Let's make it."
        profile.contact_text = (
            "Commissions, collaborations, or a project that needs a fresh pair of eyes. "
            "Tell me what you're building."
        )
        profile.footer_note = "3D art, motion, and the occasional line of code."
        profile.meta_description = (
            "Portfolio of Michael, a 3D artist and developer. Renders, motion studies, "
            "projects, and studio notes."
        )
        profile.save()
        self.stdout.write("Profile ready.")

        for name, category, description, order in SKILLS:
            Skill.objects.update_or_create(
                name=name,
                category=category,
                defaults={"description": description, "order": order, "is_active": True},
            )

        for order, (platform, label, url, sort) in enumerate(SOCIALS, start=1):
            SocialLink.objects.update_or_create(
                platform=platform,
                defaults={"label": label, "url": url, "order": sort, "is_active": True},
            )

        categories = {}
        for name, slug, description, order in CATEGORIES:
            category, _ = GalleryCategory.objects.update_or_create(
                slug=slug,
                defaults={"name": name, "description": description, "order": order},
            )
            categories[slug] = category

        created_images = 0
        for item in GALLERY:
            if GalleryImage.objects.filter(slug=item["slug"]).exists():
                continue
            image = GalleryImage(
                title=item["title"],
                slug=item["slug"],
                description=item["description"],
                category=categories[item["category"]],
                alt_text=item["alt"],
                software=item["software"],
                featured=item.get("featured", False),
                is_published=True,
                order=item["order"],
            )
            image.image.save(item["file"], ContentFile(demo_bytes(item["file"])), save=False)
            image.save()
            created_images += 1
        self.stdout.write(f"Gallery images created: {created_images}.")

        for item in PROJECTS:
            existing = Project.objects.filter(slug=item["slug"]).first()
            if existing:
                continue
            project = Project(
                title=item["title"],
                slug=item["slug"],
                summary=item["summary"],
                description=item["description"],
                stack=item["stack"],
                repo_url=item.get("repo_url", ""),
                live_url=item.get("live_url", ""),
                live_label=item.get("live_label", "Open project"),
                featured=item.get("featured", False),
                is_published=True,
                order=item["order"],
            )
            project.cover_image.save(
                item["cover"], ContentFile(demo_bytes(item["cover"])), save=False
            )
            project.save()

        for item in ARTICLES:
            if Article.objects.filter(slug=item["slug"]).exists():
                continue
            article = Article(
                title=item["title"],
                slug=item["slug"],
                topic=item["topic"],
                excerpt=item["excerpt"],
                body=item["body"],
                featured=item["featured"],
                is_published=True,
                published_at=item["published_at"],
            )
            article.cover_image.save(
                item["cover"], ContentFile(demo_bytes(item["cover"])), save=False
            )
            article.save()

        Video.objects.update_or_create(
            slug=VIDEO["slug"],
            defaults={
                "title": VIDEO["title"],
                "description": VIDEO["description"],
                "source_type": Video.SourceType.YOUTUBE,
                "youtube_url": VIDEO["youtube_url"],
                "featured": True,
                "is_published": True,
                "order": 1,
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Starter content is ready. Replace the sample text, links, and renders "
                "from Django admin whenever you like."
            )
        )
