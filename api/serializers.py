import os

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from api.models import CustomUser, GalleryImage, QuoteRequest

ALLOWED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}


def _absolute_url(request, url: str) -> str:
    if request and url.startswith("/"):
        return request.build_absolute_uri(url)
    return url


def validate_uploaded_image(value):
    ext = os.path.splitext(value.name)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTS:
        raise serializers.ValidationError("Use PNG, JPG, GIF, or WebP.")
    max_bytes = getattr(settings, "QUOTE_IMAGE_MAX_BYTES", 10 * 1024 * 1024)
    if value.size and value.size > max_bytes:
        raise serializers.ValidationError("The image must be 10 MB or smaller.")
    return value


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = CustomUser
        fields = ["email", "name", "password"]

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        return CustomUser.objects.create_user(**validated_data)


class MeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ["id", "email", "name", "preferred_locale", "is_staff"]
        read_only_fields = fields


class GalleryImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = GalleryImage
        fields = ["id", "kind", "title", "image", "image_url", "sort_order", "created_at"]
        extra_kwargs = {"image": {"write_only": True}}

    def get_image_url(self, obj):
        return _absolute_url(self.context.get("request"), obj.image.url)

    def validate_image(self, value):
        return validate_uploaded_image(value)


class QuoteCreateSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = QuoteRequest
        fields = ["name", "email", "phone", "message", "image"]

    def validate_name(self, value):
        value = (value or "").strip()
        if len(value) < 2:
            raise serializers.ValidationError("Please enter your name.")
        return value

    def validate_message(self, value):
        value = (value or "").strip()
        if len(value) < 10:
            raise serializers.ValidationError("Please describe the tattoo in a bit more detail.")
        return value

    def validate_image(self, value):
        if not value:
            return value
        return validate_uploaded_image(value)


class QuoteSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = QuoteRequest
        fields = [
            "id",
            "name",
            "email",
            "phone",
            "message",
            "image_url",
            "status",
            "reply_text",
            "replied_at",
            "created_at",
        ]
        read_only_fields = fields

    def get_image_url(self, obj):
        if not obj.image:
            return None
        return _absolute_url(self.context.get("request"), obj.image.url)


class QuoteReplySerializer(serializers.Serializer):
    reply_text = serializers.CharField(min_length=4)
