from django.db import models
import secrets
from django.contrib.auth.hashers import make_password

def generate_unique_slug():
    # Generates a random 8-character alphanumeric string
    return secrets.token_urlsafe(6)

class Paste(models.Model):
    slug = models.SlugField(max_length=12, unique=True, blank=True, editable=False)
    password = models.CharField(max_length=128, null=True, blank=True)
    owner = models.ForeignKey("acc.User", on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=255)
    views = models.PositiveIntegerField(default=0)
    content = models.TextField()
    language = models.CharField(max_length=50, default="text")
    visibility = models.CharField(max_length=20, default="public")
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    burn_after_reading = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.password and not self.password.startswith(('pbkdf2_sha256$', 'bcrypt')):
            self.password = make_password(self.password)

        if not self.slug:
            # Keep generating until a unique one is found
            self.slug = generate_unique_slug()
            while Paste.objects.filter(slug=self.slug).exists():
                self.slug = generate_unique_slug()
        super().save(*args, **kwargs)