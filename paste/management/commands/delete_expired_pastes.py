from django.core.management.base import BaseCommand
from django.utils import timezone
from paste.models import Paste  # Replace paste_app with your actual app name

class Command(BaseCommand):
    help = 'Deletes all pastes where the expiration time has passed.'

    def handle(self, *args, **options):
        now = timezone.now()
        # Find all pastes where expires_at is in the past
        expired_pastes = Paste.objects.filter(expires_at__lt=now)
        count = expired_pastes.count()
        
        expired_pastes.delete()
        
        self.stdout.write(self.style.SUCCESS(f'Successfully deleted {count} expired paste(s).'))