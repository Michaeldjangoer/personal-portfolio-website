from django import forms
from django.contrib import admin
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.html import format_html

from .models import Project, SiteProfile, Skill, SocialLink


class SiteProfileAdminForm(forms.ModelForm):
    class Meta:
        model = SiteProfile
        fields = "__all__"
        widgets = {
            "hero_title": forms.Textarea(attrs={"rows": 2, "cols": 60}),
        }


@admin.register(SiteProfile)
class SiteProfileAdmin(admin.ModelAdmin):
    form = SiteProfileAdminForm
    fieldsets = (
        (
            "Identity",
            {
                "fields": (
                    "full_name",
                    "brand_mark",
                    "role",
                    "location",
                    "availability",
                    "email",
                    "portrait",
                    "resume",
                )
            },
        ),
        ("Homepage hero", {"fields": ("hero_title", "hero_intro")}),
        ("About section", {"fields": ("about_title", "about_body")}),
        (
            "Contact & footer",
            {"fields": ("contact_heading", "contact_text", "footer_note", "meta_description")},
        ),
    )

    def changelist_view(self, request, extra_context=None):
        profile = SiteProfile.load()
        return HttpResponseRedirect(
            reverse("admin:core_siteprofile_change", args=[profile.pk])
        )

    def has_add_permission(self, request):
        return not SiteProfile.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "description", "order", "is_active")
    list_editable = ("category", "order", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("name", "category", "description")
    ordering = ("category", "order", "name")


@admin.register(SocialLink)
class SocialLinkAdmin(admin.ModelAdmin):
    list_display = ("display_label", "platform", "url", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("platform", "is_active")
    ordering = ("order", "platform")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "featured",
        "is_published",
        "order",
        "created_at",
    )
    list_editable = ("featured", "is_published", "order")
    list_filter = ("featured", "is_published")
    search_fields = ("title", "summary", "stack")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("cover_preview",)
    fieldsets = (
        (
            "Project",
            {
                "fields": (
                    "title",
                    "slug",
                    "summary",
                    "cover_image",
                    "cover_preview",
                    "stack",
                )
            },
        ),
        ("Links", {"fields": ("repo_url", "live_url", "live_label")}),
        ("Story", {"fields": ("description",)}),
        ("Publishing", {"fields": ("featured", "is_published", "order")}),
    )

    @admin.display(description="Cover preview")
    def cover_preview(self, obj):
        if obj and obj.cover_image:
            return format_html(
                '<img src="{}" alt="" style="max-width:320px;height:auto;border-radius:4px;">',
                obj.cover_image.url,
            )
        return "No cover uploaded yet."
