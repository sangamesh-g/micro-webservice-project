"""
Management command to cleanup expired sessions

Usage:
    python manage.py cleanup_expired_sessions
    
Can be run as a cron job or scheduled task:
    # Every hour
    0 * * * * cd /path/to/project && python manage.py cleanup_expired_sessions
"""

from django.core.management.base import BaseCommand
from apps.users.services.session_service import cleanup_expired_sessions


class Command(BaseCommand):
    help = 'Cleanup expired user sessions'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('🧹 Cleaning up expired sessions...'))
        
        count = cleanup_expired_sessions()
        
        if count > 0:
            self.stdout.write(
                self.style.SUCCESS(f'✅ Successfully deactivated {count} expired session(s)')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS('✅ No expired sessions found')
            )
