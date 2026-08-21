from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from api.views import HealthView, MeView, RegisterView
from api.views_studio import (
    ContactView,
    GalleryDetailView,
    GalleryListCreateView,
    QuoteCreateView,
    QuoteListView,
    QuoteReplyView,
)

urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("contact/", ContactView.as_view(), name="contact"),
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/token/", TokenObtainPairView.as_view(), name="auth-token"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="auth-token-refresh"),
    path("auth/me/", MeView.as_view(), name="auth-me"),
    path("gallery/", GalleryListCreateView.as_view(), name="gallery"),
    path("gallery/<int:pk>/", GalleryDetailView.as_view(), name="gallery-detail"),
    path("quotes/", QuoteCreateView.as_view(), name="quotes-create"),
    path("admin/quotes/", QuoteListView.as_view(), name="admin-quotes"),
    path("admin/quotes/<int:pk>/reply/", QuoteReplyView.as_view(), name="admin-quotes-reply"),
]
