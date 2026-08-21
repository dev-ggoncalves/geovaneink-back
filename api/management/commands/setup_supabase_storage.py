from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create the public Supabase Storage bucket used for media uploads."

    def handle(self, *args, **options):
        if not settings.SUPABASE_URL or not (settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_KEY):
            raise CommandError("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY or SUPABASE_KEY are required.")

        from supabase import create_client

        client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_KEY,
        )
        bucket = settings.SUPABASE_STORAGE_BUCKET

        try:
            client.storage.create_bucket(
                bucket,
                options={"public": True, "file_size_limit": 10 * 1024 * 1024},
            )
            self.stdout.write(self.style.SUCCESS(f"Created public bucket '{bucket}'."))
        except Exception as exc:
            message = str(exc).lower()
            if "already exists" in message or "duplicate" in message:
                self.stdout.write(self.style.WARNING(f"Bucket '{bucket}' already exists."))
            else:
                raise CommandError(f"Failed to create bucket '{bucket}': {exc}") from exc
