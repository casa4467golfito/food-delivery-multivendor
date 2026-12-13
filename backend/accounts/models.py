import uuid

from django.db import models


class DemoAccount(models.Model):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        CUSTOMER = "CUSTOMER", "Customer"
        STORE = "STORE", "Store"
        RIDER = "RIDER", "Rider"

    class Mode(models.TextChoices):
        MULTI = "MULTI", "Multi-vendor"
        SINGLE = "SINGLE", "Single-vendor"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    identifier = models.CharField(max_length=254, unique=True)
    role = models.CharField(max_length=16, choices=Role.choices)
    mode = models.CharField(max_length=8, choices=Mode.choices)
    password_hash = models.CharField(max_length=128)
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=32, blank=True)
    email_is_verified = models.BooleanField(default=False)
    phone_is_verified = models.BooleanField(default=False)
    picture = models.URLField(blank=True)
    notification_token = models.CharField(max_length=255, blank=True)
    is_order_notification = models.BooleanField(default=True)
    is_offer_notification = models.BooleanField(default=True)
    restaurant_id = models.UUIDField(default=uuid.uuid4, editable=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["role", "mode", "identifier"]

    def save(self, *args, **kwargs):
        self.identifier = self.identifier.strip().lower()
        super().save(*args, **kwargs)
