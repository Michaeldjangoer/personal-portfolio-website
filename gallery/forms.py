from django import forms
from django.forms import modelformset_factory

from .models import GalleryImage


class GalleryBulkRowForm(forms.ModelForm):
    """One upload row. Empty rows are ignored; partially filled rows explain what is missing."""

    class Meta:
        model = GalleryImage
        fields = ["image", "title", "description", "category", "alt_text"]
        widgets = {
            "image": forms.ClearableFileInput(
                attrs={"class": "bulk-row__file", "accept": "image/*"}
            ),
            "title": forms.TextInput(
                attrs={"class": "bulk-row__title", "placeholder": "e.g. Soft Machine"}
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "bulk-row__description",
                    "rows": 3,
                    "placeholder": "Short description shown under the image and in the lightbox.",
                }
            ),
            "category": forms.Select(attrs={"class": "bulk-row__category"}),
            "alt_text": forms.TextInput(
                attrs={
                    "class": "bulk-row__alt",
                    "placeholder": "Optional: describe the image for screen readers.",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in ("image", "title", "description", "category", "alt_text"):
            self.fields[field_name].required = False

    def clean(self):
        cleaned = super().clean()
        has_content = any(
            cleaned.get(field) for field in ("image", "title", "description")
        )
        if not has_content:
            return cleaned
        if not cleaned.get("image"):
            self.add_error("image", "Choose an image file for this row.")
        if not cleaned.get("title"):
            self.add_error("title", "Add a title for this image.")
        if not cleaned.get("description"):
            self.add_error("description", "Add a short description for this image.")
        return cleaned


GalleryBulkFormSet = modelformset_factory(
    GalleryImage,
    form=GalleryBulkRowForm,
    extra=4,
    can_delete=False,
)
