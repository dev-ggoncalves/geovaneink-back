import logging
import mimetypes
import os

from django.conf import settings
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible

logger = logging.getLogger(__name__)


class StorageUploadError(OSError):
    """Raised when a file cannot be persisted to remote storage."""


@deconstructible
class SupabaseStorage(Storage):
    """Persist uploads in Supabase Storage (public bucket)."""

    def __init__(self):
        from supabase import create_client

        self.bucket = settings.SUPABASE_STORAGE_BUCKET
        self.base_url = settings.SUPABASE_URL.rstrip("/")
        api_key = settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_KEY
        if not api_key:
            raise ValueError("SUPABASE_SERVICE_ROLE_KEY or SUPABASE_KEY is required for SupabaseStorage.")
        self.client = create_client(settings.SUPABASE_URL, api_key)

    def _normalize_name(self, name: str) -> str:
        return name.replace("\\", "/").lstrip("/")

    def url(self, name: str) -> str:
        name = self._normalize_name(name)
        return f"{self.base_url}/storage/v1/object/public/{self.bucket}/{name}"

    def _save(self, name: str, content) -> str:
        name = self._normalize_name(name)
        data = content.read()
        content_type = getattr(content, "content_type", None)
        if not content_type:
            content_type, _ = mimetypes.guess_type(name)
        content_type = content_type or "application/octet-stream"

        try:
            self.client.storage.from_(self.bucket).upload(
                name,
                data,
                file_options={"content-type": content_type, "upsert": "true"},
            )
        except Exception as exc:
            logger.exception("Supabase upload failed for %s", name)
            raise StorageUploadError(f"Falha ao enviar arquivo: {exc}") from exc
        return name

    def delete(self, name: str) -> None:
        name = self._normalize_name(name)
        try:
            self.client.storage.from_(self.bucket).remove([name])
        except Exception:
            logger.exception("Failed to delete Supabase object: %s", name)

    def exists(self, name: str) -> bool:
        name = self._normalize_name(name)
        folder, filename = os.path.split(name)
        try:
            items = self.client.storage.from_(self.bucket).list(folder or "")
            return any(item.get("name") == filename for item in items)
        except Exception:
            return False
