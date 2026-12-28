from django import template
from django.utils.safestring import mark_safe
import markdown as markdown_lib

register = template.Library()


@register.filter(name="markdownify")
def markdownify(value):
    """Render admin-authored Markdown to HTML."""
    html = markdown_lib.markdown(
        value or "",
        extensions=["extra", "sane_lists", "smarty"],
        output_format="html",
    )
    return mark_safe(html)
