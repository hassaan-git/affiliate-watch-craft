from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class ImageCleanupModel(models.Model):
    """Deletes old image files from disk when an image is replaced or the row is deleted."""

    image_field = "image"  # name of the ImageField on the subclass

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        old_name = None
        if self.pk:
            old_name = (
                type(self)
                .objects.filter(pk=self.pk)
                .values_list(self.image_field, flat=True)
                .first()
            )
        super().save(*args, **kwargs)
        current = getattr(self, self.image_field)
        if old_name and old_name != current.name:
            current.storage.delete(old_name)

    def delete(self, *args, **kwargs):
        current = getattr(self, self.image_field)
        name, storage = current.name, current.storage
        result = super().delete(*args, **kwargs)
        if name:
            storage.delete(name)
        return result


class Product(ImageCleanupModel):
    class Category(models.TextChoices):
        QUARTZ = "quartz", "Quartz"
        MECHANICAL = "mechanical", "Mechanical"
        AUTOMATIC = "automatic", "Automatic"
        SOLAR = "solar", "Solar"
        ANALOG = "analog", "Analog"
        DIGITAL = "digital", "Digital"
        HYBRID = "hybrid", "Hybrid"

    image_field = "image"

    title = models.CharField(max_length=150)
    # default="" lets existing products migrate without a wrong label;
    # the form still requires you to pick a category for new/edited products.
    category = models.CharField(
        max_length=20, choices=Category.choices, default=""
    )
    description = models.TextField(blank=True)
    highlights = models.TextField(
        blank=True,
        help_text="Key features shown as bullet points on the details page. One per line.",
    )
    # The main image: shown first and used as the card's default picture.
    image = models.ImageField(upload_to="products/%Y/%m/")
    affiliate_url = models.URLField(
        max_length=500,
        help_text="The full affiliate link visitors will be sent to.",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Untick to hide this product from the public homepage.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    @property
    def image_urls(self):
        """Main image first, then the extra gallery images in order."""
        urls = [self.image.url]
        urls += [g.image.url for g in self.gallery.all()]
        return urls

    def get_absolute_url(self):
        return reverse("product_detail", args=[self.pk])

    @property
    def highlight_list(self):
        """The highlights text as a list of non-empty lines."""
        return [line.strip() for line in self.highlights.splitlines() if line.strip()]

    def delete(self, *args, **kwargs):
        # Deleting the product cascades to its gallery rows in the database,
        # but that does not remove their files, so collect them first.
        gallery_files = [(g.image.name, g.image.storage) for g in self.gallery.all()]
        result = super().delete(*args, **kwargs)
        for name, storage in gallery_files:
            if name:
                storage.delete(name)
        return result


class ProductImage(ImageCleanupModel):
    """An extra picture of a product (the main one lives on Product.image)."""

    image_field = "image"

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="gallery"
    )
    image = models.ImageField(upload_to="products/%Y/%m/")
    position = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return f"{self.product.title} (image {self.position + 1})"


class Post(ImageCleanupModel):
    """A blog article written by the owner."""

    image_field = "cover_image"

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True, editable=False)
    summary = models.CharField(
        max_length=300,
        blank=True,
        help_text="Short teaser shown on the blog list. Leave empty to use the start of the article.",
    )
    content = models.TextField(help_text="A blank line starts a new paragraph.")
    cover_image = models.ImageField(upload_to="blog/%Y/%m/", blank=True)
    is_published = models.BooleanField(
        default=True,
        help_text="Untick to keep this as a draft that only you can see.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("blog_detail", args=[self.slug])

    def _make_unique_slug(self):
        base = slugify(self.title)[:200] or "post"
        slug, n = base, 2
        while Post.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug = f"{base}-{n}"
            n += 1
        return slug

    def save(self, *args, **kwargs):
        # The slug is created once, so links to the post never change later.
        if not self.slug:
            self.slug = self._make_unique_slug()
        super().save(*args, **kwargs)
