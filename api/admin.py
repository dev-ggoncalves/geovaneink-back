from django.contrib import admin

from api.models import CustomUser, GalleryImage, QuoteRequest


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ["email", "name", "is_staff", "is_active", "date_joined"]
    search_fields = ["email", "name"]
    list_filter = ["is_staff", "is_active"]


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ["id", "kind", "title", "created_at"]
    list_filter = ["kind"]


@admin.register(QuoteRequest)
class QuoteRequestAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "email", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["name", "email", "phone"]
