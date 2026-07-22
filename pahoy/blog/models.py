import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Post(models.Model):
    class Status(models.IntegerChoices):
        DRAFT = 1, "Draft"
        PUBLISHED = 2, "Published"
        ARCHIVED = 3, "Archived"

    # Core Content
    title = models.CharField(max_length=255)
    slug = models.SlugField(
        max_length=255,
        unique_for_date="published_at",
        help_text="URL-friendly identifier",
    )
    summary = models.TextField(
        max_length=500,
        blank=True,
        help_text="Short excerpt for listings and SEO description",
    )
    content = models.TextField()  # Or RichTextField if using CKEditor/TinyMCE

    # Media & Assets
    featured_image = models.ImageField(
        upload_to="blog/featured/%Y/%m/",
        blank=True,
        null=True,
    )

    # 4. Relationships
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.DO_NOTHING,
        related_name="blog_posts",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="posts",
    )

    # 5. Publishing Controls & Metrics
    status = models.PositiveSmallIntegerField(
        choices=Status.choices,
        default=Status.DRAFT,
    )
    views_count = models.PositiveIntegerField(default=0)
    allow_comments = models.BooleanField(default=False)

    # 6. Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(
        default=timezone.now,
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ["-published_at"]
        indexes = [
            models.Index(fields=["-published_at"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        # Fallback to auto-generate slug if left blank
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)