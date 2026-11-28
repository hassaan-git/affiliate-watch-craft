from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.db import transaction
from django.db.models import Max

from .models import Post, Product, ProductImage

MAX_IMAGE_MB = 5
MAX_EXTRA_IMAGES = 8  # extra gallery images per product (on top of the main one)


def _check_image_size(image):
    # Only freshly uploaded files have a size to check.
    if image and hasattr(image, "size") and image.size > MAX_IMAGE_MB * 1024 * 1024:
        raise forms.ValidationError(f"Image must be smaller than {MAX_IMAGE_MB} MB.")
    return image


class MultipleFileInput(forms.FileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    """An ImageField that accepts several files at once and returns a list."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault(
            "widget",
            MultipleFileInput(attrs={"class": "form-control-file", "accept": "image/*"}),
        )
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_clean = super().clean
        if isinstance(data, (list, tuple)):
            return [single_clean(d, initial) for d in data]
        return [single_clean(data, initial)] if data else []


class OwnerLoginForm(AuthenticationForm):
    """Login form that only lets superusers (the site owner) in."""

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_superuser:
            # Same message as a wrong password so nobody can probe accounts.
            raise forms.ValidationError(
                self.error_messages["invalid_login"],
                code="invalid_login",
                params={"username": self.username_field.verbose_name},
            )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"class": "form-control", "autofocus": True, "placeholder": "Username"}
        )
        self.fields["password"].widget.attrs.update(
            {"class": "form-control", "placeholder": "Password"}
        )


class ProductForm(forms.ModelForm):
    # Extra pictures to add (optional, several at once).
    extra_images = MultipleImageField(required=False)
    # Ids of existing extra pictures to remove (edit page checkboxes).
    remove_images = forms.ModelMultipleChoiceField(
        queryset=ProductImage.objects.none(), required=False
    )

    class Meta:
        model = Product
        fields = [
            "title", "category", "image", "affiliate_url",
            "description", "highlights", "is_active",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-control"}),
            "image": forms.ClearableFileInput(
                attrs={"class": "form-control-file", "accept": "image/*"}
            ),
            "affiliate_url": forms.URLInput(
                attrs={"class": "form-control", "placeholder": "https://..."}
            ),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "highlights": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 6,
                    "placeholder": "42mm large face\n3ATM water resistant\nAdjustable stainless steel strap",
                }
            ),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Force an explicit choice instead of silently pre-selecting one.
        field = self.fields["category"]
        assert isinstance(field, forms.ChoiceField)
        field.choices = [("", "Select a category...")] + list(Product.Category.choices)
        field.required = True
        if not self.instance.pk:
            self.initial["category"] = ""

        # Only this product's own extra images can be ticked for removal.
        remove = self.fields["remove_images"]
        assert isinstance(remove, forms.ModelMultipleChoiceField)
        if self.instance.pk:
            remove.queryset = self.instance.gallery.all()

    def clean_image(self):
        return _check_image_size(self.cleaned_data.get("image"))

    def clean_extra_images(self):
        files = self.cleaned_data.get("extra_images") or []
        for f in files:
            _check_image_size(f)
        return files

    def clean(self):
        cleaned = super().clean()
        new = cleaned.get("extra_images") or []
        removed = cleaned.get("remove_images") or []
        existing = self.instance.gallery.count() if self.instance.pk else 0
        if existing - len(removed) + len(new) > MAX_EXTRA_IMAGES:
            self.add_error(
                "extra_images",
                f"A product can have at most {MAX_EXTRA_IMAGES} extra images "
                f"(plus the main one).",
            )
        return cleaned

    def save(self, commit=True):
        product = super().save(commit=commit)
        if commit:
            self.save_gallery(product)
        return product

    def save_gallery(self, product):
        with transaction.atomic():
            # .delete() on each row so its file is removed from disk too.
            for img in self.cleaned_data.get("remove_images") or []:
                img.delete()

            new_files = self.cleaned_data.get("extra_images") or []
            if new_files:
                last = product.gallery.aggregate(m=Max("position"))["m"]
                start = 0 if last is None else last + 1
                for offset, f in enumerate(new_files):
                    ProductImage.objects.create(
                        product=product, image=f, position=start + offset
                    )


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "summary", "content", "cover_image", "is_published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "summary": forms.TextInput(attrs={"class": "form-control"}),
            "content": forms.Textarea(attrs={"class": "form-control", "rows": 14}),
            "cover_image": forms.ClearableFileInput(
                attrs={"class": "form-control-file", "accept": "image/*"}
            ),
            "is_published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_cover_image(self):
        return _check_image_size(self.cleaned_data.get("cover_image"))
