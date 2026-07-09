from django.db import models
import secrets

def generate_unique_slug():
    # Generates a random 8-character alphanumeric string
    return secrets.token_urlsafe(6)

class Paste(models.Model):
    slug = models.SlugField(max_length=12, unique=True, blank=True, editable=False)
    owner = models.ForeignKey("acc.User", on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=255)
    views = models.PositiveIntegerField(default=0)
    content = models.TextField()
    language = models.CharField(max_length=50, default="text")
    visibility = models.CharField(max_length=20, default="public")
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            # Keep generating until a unique one is found
            self.slug = generate_unique_slug()
            while Paste.objects.filter(slug=self.slug).exists():
                self.slug = generate_unique_slug()
        super().save(*args, **kwargs)