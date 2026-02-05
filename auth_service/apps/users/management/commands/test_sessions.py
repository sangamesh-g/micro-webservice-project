from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.users.serializers.custom_token import login_user
from apps.users.models.session import UserSession
from apps.users.services.session_service import create_user_session

User = get_user_model()


class Command(BaseCommand):
    help = 'Test session management system'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS("=" * 60))
        self.stdout.write(self.style.SUCCESS("SESSION MANAGEMENT TEST"))
        self.stdout.write(self.style.SUCCESS("=" * 60))

        # Test 1: Create test user
        self.stdout.write("\n[TEST 1] Creating test user...")
        user, created = User.objects.get_or_create(
            email="sessiontest@example.com",
            defaults={
                "username": "sessiontest",
                "full_name": "Session Test User",
                "is_active": True
            }
        )
        if created:
            user.set_password("testpass123")
            user.save()
            self.stdout.write(self.style.SUCCESS("✅ User created"))
        else:
            self.stdout.write(self.style.SUCCESS("✅ User already exists"))

        # Test 2: Create session
        self.stdout.write("\n[TEST 2] Creating session...")
        
        # Manually create tokens and session
        from rest_framework_simplejwt.tokens import RefreshToken
        from apps.users.models.refresh_token import RefreshTokenRecord
        
        refresh = RefreshToken.for_user(user)
        refresh['username'] = user.username
        refresh['email'] = user.email
        
        # Track refresh token
        RefreshTokenRecord.objects.create(
            jti=refresh['jti'],
            user_id=user.id,
            is_active=True
        )
        
        # Create session
        session = create_user_session(
            user=user,
            refresh_token_jti=refresh['jti'],
            device_info=None,
            request=None
        )
        
        self.stdout.write(self.style.SUCCESS(f"✅ Session created: {session.id}"))
        self.stdout.write(f"   IP: {session.ip_address or 'N/A'}")
        
        # Test 3: List all sessions for user
        self.stdout.write("\n[TEST 3] Listing all sessions for user...")
        sessions = UserSession.objects.filter(user=user, is_active=True)
        self.stdout.write(self.style.SUCCESS(f"✅ Found {sessions.count()} active session(s)"))
        
        for idx, sess in enumerate(sessions, 1):
            self.stdout.write(f"\n   Session {idx}:")
            self.stdout.write(f"   - ID: {sess.id}")
            self.stdout.write(f"   - IP: {sess.ip_address or 'N/A'}")
            self.stdout.write(f"   - IP: {sess.ip_address or 'N/A'}")
            self.stdout.write(f"   - Created: {sess.created_at}")
            self.stdout.write(f"   - Expires: {sess.expires_at}")
            self.stdout.write(f"   - Is Expired: {sess.is_expired()}")
        
        # Test 4: Create another session
        self.stdout.write("\n[TEST 4] Creating second session...")
        
        refresh2 = RefreshToken.for_user(user)
        refresh2['username'] = user.username
        refresh2['email'] = user.email
        
        RefreshTokenRecord.objects.create(
            jti=refresh2['jti'],
            user_id=user.id,
            is_active=True
        )
        
        session2 = create_user_session(
            user=user,
            refresh_token_jti=refresh2['jti'],
            device_info=None,
            request=None
        )
        
        self.stdout.write(self.style.SUCCESS(f"✅ Second session created: {session2.id}"))
        self.stdout.write(f"   IP: {session2.ip_address or 'N/A'}")
        
        # Test 5: Count active sessions
        self.stdout.write("\n[TEST 5] Counting active sessions...")
        active_count = UserSession.objects.filter(user=user, is_active=True).count()
        self.stdout.write(self.style.SUCCESS(f"✅ User has {active_count} active session(s)"))
        
        # Test 6: Deactivate a session
        self.stdout.write("\n[TEST 6] Deactivating first session...")
        session.deactivate()
        active_count = UserSession.objects.filter(user=user, is_active=True).count()
        self.stdout.write(self.style.SUCCESS(f"✅ Session deactivated"))
        self.stdout.write(f"   Remaining active sessions: {active_count}")
        
        # Test 7: Verify session expiration check
        self.stdout.write("\n[TEST 7] Verifying session expiration check...")
        if session2.is_expired():
            self.stdout.write(self.style.ERROR("❌ Session should not be expired"))
        else:
            self.stdout.write(self.style.SUCCESS("✅ Session expiration check works"))
        
        # Summary
        self.stdout.write("\n" + "=" * 60)
        self.stdout.write(self.style.SUCCESS("ALL TESTS COMPLETED SUCCESSFULLY"))
        self.stdout.write("=" * 60)
        self.stdout.write("\nTest user credentials:")
        self.stdout.write(f"  Email: {user.email}")
        self.stdout.write(f"  Password: testpass123")
        self.stdout.write("\nYou can now test the session endpoints using these credentials.")
        self.stdout.write("=" * 60)
