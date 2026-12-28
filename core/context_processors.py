from .models import SiteProfile, SocialLink


def site_context(request):
    """Expose the owner's profile and active social links to every template."""
    return {
        "studio": SiteProfile.load(),
        "social_links": SocialLink.objects.filter(is_active=True),
    }
