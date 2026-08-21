import os

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include("api.urls")),
]

_serve_media = os.getenv(
    "SERVE_MEDIA",
    "true" if os.getenv("DATABASE_URL") else "false",
).lower() in ("true", "1", "yes")

if settings.DEBUG or _serve_media:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
