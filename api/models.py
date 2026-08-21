from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


class CustomUserManager(UserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("O e-mail é obrigatório.")
        extra_fields.pop("username", None)
        return super().create_user(email, email=email, password=password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.pop("username", None)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return super().create_superuser(email, email=email, password=password, **extra_fields)


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=150, blank=True, default="")
    preferred_locale = models.CharField(
        max_length=5,
        choices=[("pt", "Português"), ("en", "English"), ("es", "Español")],
        default="pt",
    )

    objects = CustomUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        db_table = "api_customuser"

    def __str__(self):
        return self.email


class GalleryImage(models.Model):
    KIND_PORTFOLIO = "portfolio"
    KIND_FLASH = "flash"
    KIND_CHOICES = [
        (KIND_PORTFOLIO, "Portfólio"),
        (KIND_FLASH, "Arte disponível"),
    ]

    kind = models.CharField(max_length=20, choices=KIND_CHOICES)
    title = models.CharField(max_length=150, blank=True, default="")
    image = models.ImageField(upload_to="gallery/")
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "api_galleryimage"
        ordering = ["sort_order", "-created_at"]

    def __str__(self):
        return self.title or f"{self.kind} #{self.pk}"


class QuoteRequest(models.Model):
    STATUS_NEW = "new"
    STATUS_ANSWERED = "answered"
    STATUS_CHOICES = [
        (STATUS_NEW, "Novo"),
        (STATUS_ANSWERED, "Respondido"),
    ]

    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True, default="")
    message = models.TextField()
    image = models.ImageField(upload_to="quotes/", blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
    reply_text = models.TextField(blank=True, default="")
    replied_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "api_quoterequest"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} <{self.email}>"
