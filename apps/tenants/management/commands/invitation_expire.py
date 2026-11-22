from django.core.management.base import BaseCommand

from apps.tenants.tasks.invitations import expire_pending_invitations


class Command(BaseCommand):
    help = "Mark expired pending invitations. Runs the same logic as the Celery task."

    def handle(self, *args, **options):
        result = expire_pending_invitations()
        self.stdout.write(self.style.SUCCESS(f"checked={result['checked']} marked={result['marked']}"))