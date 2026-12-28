from django.db import models
from django.urls import reverse
from django.utils.text import slugify


def unique_slugify(instance, source, slug_field="slug", max_length=180):
    """Return a URL-safe slug that is unique for the instance's model."""
    model = instance.__class__
    base = slugify(source)[:max_length].strip("-") or "item"
    slug = base
    counter = 2
    queryset = model._default_manager.exclude(pk=instance.pk)
    while queryset.filter(**{slug_field: slug}).exists():
        suffix = f"-{counter}"
        slug = f"{base[: max_length - len(suffix)]}{suffix}"
        counter += 1
    return slug


class SiteProfile(models.Model):
    """Singleton holding the owner's identity and homepage copy."""

    full_name = models.CharField(max_length=120, default="Michael")
    brand_mark = models.CharField(
        max_length=12,
        default="3D",
        help_text="Short chip shown beside your name in the header, e.g. 3D.",
    )
    role = models.CharField(max_length=140, default="3D Artist & Developer")
    hero_title = models.TextField(
        max_length=180,
        default="Worlds,\nrendered with intent.",
        help_text="Main headline. Line breaks are preserved.",
    )
    hero_intro = models.TextField(
        default=(
            "I'm Michael, a 3D artist and developer. I shape light, form, and "
            "motion into renders that feel tangible, then build the places that "
            "show them off."
        )
    )
    about_title = models.CharField(
        max_length=180, default="I'm Michael. I make digital space feel tangible."
    )
    about_body = models.TextField(
        default=(
            "I work where visual craft meets technical curiosity. My process moves "
            "between modeling, lighting, and look development, and the code that "
            "helps an idea reach the screen.\n\n"
            "This site is both a portfolio and a working studio: a home for renders, "
            "motion studies, and notes from projects in progress. When I'm not "
            "refining a frame, I'm usually taking things apart to see how they're "
            "made."
        ),
        help_text="Supports Markdown: headings, lists, links, emphasis, and quotes.",
    )
    location = models.CharField(
        max_length=120, blank=True, default="Working worldwide"
    )
    availability = models.CharField(
        max_length=160, blank=True, default="Open to collaborations"
    )
    email = models.EmailField(
        blank=True, help_text="Shown as a contact button when set."
    )
    contact_heading = models.CharField(
        max_length=180, default="Have a world in mind? Let's make it."
    )
    contact_text = models.TextField(
        blank=True,
        default=(
            "Commissions, collaborations, or a project that needs a fresh pair of "
            "eyes. Tell me what you're building."
        ),
    )
    footer_note = models.CharField(
        max_length=200,
        blank=True,
        default="3D art, motion, and the occasional line of code.",
    )
    meta_description = models.CharField(
        max_length=300,
        blank=True,
        default=(
            "Portfolio of Michael, a 3D artist and developer. Renders, motion "
            "studies, projects, and studio notes."
        ),
    )
    portrait = models.ImageField(
        upload_to="profile/", blank=True, help_text="Optional portrait for the about section."
    )
    resume = models.FileField(
        upload_to="profile/resume/", blank=True, help_text="Optional PDF resume or CV."
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "site profile"
        verbose_name_plural = "site profile"

    def __str__(self):
        return self.full_name

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        profile, _ = cls.objects.get_or_create(pk=1)
        return profile

    @property
    def contact_email(self):
        return self.email or ""


class Skill(models.Model):
    name = models.CharField(max_length=80)
    category = models.CharField(
        max_length=80,
        help_text="Skills are grouped under this heading on the homepage.",
    )
    description = models.CharField(
        max_length=160, blank=True, help_text="Optional short qualifier."
    )
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["category", "order", "name"]

    def __str__(self):
        return f"{self.name} ({self.category})"


class SocialLink(models.Model):
    class Platform(models.TextChoices):
        GITHUB = "github", "GitHub"
        LINKEDIN = "linkedin", "LinkedIn"
        INSTAGRAM = "instagram", "Instagram"
        ARTSTATION = "artstation", "ArtStation"
        YOUTUBE = "youtube", "YouTube"
        BEHANCE = "behance", "Behance"
        X = "x", "X"
        WEBSITE = "website", "Website"

    platform = models.CharField(max_length=20, choices=Platform.choices)
    label = models.CharField(
        max_length=60, blank=True, help_text="Leave blank to use the platform name."
    )
    url = models.URLField(max_length=300)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "platform"]

    def __str__(self):
        return self.display_label

    @property
    def display_label(self):
        return self.label or self.get_platform_display()


class Project(models.Model):
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, blank=True, allow_unicode=False)
    summary = models.CharField(
        max_length=260, help_text="One or two lines shown in project lists."
    )
    description = models.TextField(
        blank=True, help_text="Supports Markdown. Shown on the project detail page."
    )
    cover_image = models.ImageField(
        upload_to="projects/covers/%Y/%m/",
        blank=True,
        help_text="Optional cover. Landscape images around 1600x1000 work best.",
    )
    stack = models.CharField(
        max_length=200,
        blank=True,
        help_text="Comma-separated tools or technologies, e.g. Blender, Django, Pillow.",
    )
    repo_url = models.URLField(
        max_length=300, blank=True, help_text="Optional GitHub or repository URL."
    )
    live_url = models.CharField(
        max_length=300,
        blank=True,
        help_text="Optional live URL or site path, e.g. /gallery/.",
    )
    live_label = models.CharField(
        max_length=40, blank=True, default="Open project"
    )
    featured = models.BooleanField(
        default=False, help_text="Featured projects appear on the homepage."
    )
    is_published = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slugify(self, self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("core:project_detail", kwargs={"slug": self.slug})

    @property
    def tech_list(self):
        return [item.strip() for item in self.stack.split(",") if item.strip()]
