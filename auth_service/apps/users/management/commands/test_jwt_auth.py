from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.users.serializers.custom_token import (
    get_tokens_for_user,
    logout_user,
    refresh_user_tokens
)
from common.authentication.jwt import decode_token, is_token_blacklisted
from apps.users.models.blacklistedtokens import BlacklistedToken
from apps.users.models.refresh_token import RefreshTokenRecord


class Command(BaseCommand):
    help = 'Test JWT Authentication System with detailed token tracking'

    def add_arguments(self, parser):
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Show detailed token output',
        )

    def handle(self, *args, **options):
        User = get_user_model()
        verbose = options['verbose']

        self.stdout.write(self.style.SUCCESS("=" * 60))
        self.stdout.write(self.style.SUCCESS("JWT AUTHENTICATION TEST SUITE"))
        self.stdout.write(self.style.SUCCESS("=" * 60))

        # Test 1: Create test user
        self.stdout.write("\n[TEST 1] Creating test user...")
        user, created = User.objects.get_or_create(
            email="test@example.com",
            defaults={
                "username": "testuser",
                "full_name": "Test User",
                "is_active": True
            }
        )
        if created:
            user.set_password("testpass123")
            user.save()
            self.stdout.write(self.style.SUCCESS("✅ User created"))
        else:
            self.stdout.write(self.style.SUCCESS("✅ User already exists"))

        # Test 2: Issue tokens
        self.stdout.write("\n[TEST 2] Issuing tokens...")
        tokens = get_tokens_for_user(user)
        
        if verbose:
            self.stdout.write(f"✅ Access token (first 50 chars): {tokens['access'][:50]}...")
            self.stdout.write(f"✅ Refresh token (first 50 chars): {tokens['refresh'][:50]}...")
        else:
            self.stdout.write(self.style.SUCCESS("✅ Tokens generated successfully"))

        # Test 3: Decode access token and verify custom claims
        self.stdout.write("\n[TEST 3] Decoding access token and checking custom claims...")
        claims = decode_token(tokens['access'])
        
        self.stdout.write(f"✅ user_id: {claims['user_id']}")
        self.stdout.write(f"✅ username: {claims['username']}")
        self.stdout.write(f"✅ email: {claims['email']}")
        self.stdout.write(f"✅ full_name: {claims['full_name']}")
        self.stdout.write(f"✅ is_staff: {claims['is_staff']}")
        
        if verbose:
            self.stdout.write(f"✅ jti: {claims['jti']}")

        # Verify custom claims match user data
        try:
            assert claims['username'] == user.username, "Username mismatch!"
            assert claims['email'] == user.email, "Email mismatch!"
            assert claims['full_name'] == user.full_name, "Full name mismatch!"
            self.stdout.write(self.style.SUCCESS("✅ All custom claims match user data"))
        except AssertionError as e:
            self.stdout.write(self.style.ERROR(f"❌ Claim validation failed: {e}"))
            return

        # Test 4: Check refresh token record
        self.stdout.write("\n[TEST 4] Verifying refresh token rotation tracking...")
        refresh_claims = decode_token(tokens['refresh'])
        refresh_jti = refresh_claims['jti']
        
        try:
            record = RefreshTokenRecord.objects.get(jti=refresh_jti)
            assert record.is_active == True, "Refresh token should be active!"
            
            if verbose:
                self.stdout.write(f"✅ Refresh token tracked: JTI={refresh_jti[:20]}...")
                self.stdout.write(f"✅ Status: active={record.is_active}")
            else:
                self.stdout.write(self.style.SUCCESS("✅ Refresh token rotation tracking verified"))
        except RefreshTokenRecord.DoesNotExist:
            self.stdout.write(self.style.ERROR("❌ Refresh token record not found"))
            return

        # Test 5: Refresh tokens (rotation)
        self.stdout.write("\n[TEST 5] Testing token rotation...")
        try:
            new_tokens = refresh_user_tokens(tokens['refresh'])
            self.stdout.write(self.style.SUCCESS("✅ New access token generated"))
            self.stdout.write(self.style.SUCCESS("✅ New refresh token generated"))

            # Verify old refresh token is now inactive
            old_record = RefreshTokenRecord.objects.get(jti=refresh_jti)
            assert old_record.is_active == False, "Old refresh token should be inactive!"
            self.stdout.write(self.style.SUCCESS("✅ Old refresh token marked as inactive"))

            # Verify new refresh token is tracked
            new_refresh_claims = decode_token(new_tokens['refresh'])
            new_record = RefreshTokenRecord.objects.get(jti=new_refresh_claims['jti'])
            assert new_record.is_active == True, "New refresh token should be active!"
            self.stdout.write(self.style.SUCCESS("✅ New refresh token is active"))

            # Verify claims are fresh (from database)
            new_claims = decode_token(new_tokens['access'])
            assert new_claims['username'] == user.username
            assert new_claims['email'] == user.email
            self.stdout.write(self.style.SUCCESS("✅ New tokens have fresh claims from database"))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Token rotation failed: {e}"))
            return

        # Test 6: Try to reuse old refresh token (should fail)
        self.stdout.write("\n[TEST 6] Testing refresh token reuse prevention...")
        try:
            refresh_user_tokens(tokens['refresh'])
            self.stdout.write(self.style.ERROR("❌ FAIL: Old refresh token should not work!"))
            return
        except Exception as e:
            self.stdout.write(self.style.SUCCESS(f"✅ Old refresh token correctly rejected: {str(e)[:50]}..."))

        # Test 7: Logout and blacklist
        self.stdout.write("\n[TEST 7] Testing logout and blacklist...")
        logout_user(new_tokens['refresh'], new_tokens['access'])
        self.stdout.write(self.style.SUCCESS("✅ Logout executed"))

        # Verify both tokens are blacklisted
        access_jti = new_claims['jti']
        refresh_jti_new = new_refresh_claims['jti']

        try:
            assert BlacklistedToken.objects.filter(jti=access_jti).exists(), "Access token should be blacklisted!"
            assert BlacklistedToken.objects.filter(jti=refresh_jti_new).exists(), "Refresh token should be blacklisted!"
            
            if verbose:
                self.stdout.write(f"✅ Access token blacklisted: JTI={access_jti[:20]}...")
                self.stdout.write(f"✅ Refresh token blacklisted: JTI={refresh_jti_new[:20]}...")
            else:
                self.stdout.write(self.style.SUCCESS("✅ Both tokens blacklisted successfully"))
        except AssertionError as e:
            self.stdout.write(self.style.ERROR(f"❌ Blacklist verification failed: {e}"))
            return

        # Test 8: Verify blacklisted tokens can't be used
        self.stdout.write("\n[TEST 8] Verifying blacklisted tokens are rejected...")
        try:
            assert is_token_blacklisted(access_jti) == True
            assert is_token_blacklisted(refresh_jti_new) == True
            self.stdout.write(self.style.SUCCESS("✅ Blacklist check working correctly"))

            # Try to use blacklisted refresh token
            try:
                refresh_user_tokens(new_tokens['refresh'])
                self.stdout.write(self.style.ERROR("❌ FAIL: Blacklisted refresh token should be rejected!"))
                return
            except Exception:
                self.stdout.write(self.style.SUCCESS("✅ Blacklisted refresh token correctly rejected"))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Blacklist verification failed: {e}"))
            return

        # Test 9: Test with inactive user
        self.stdout.write("\n[TEST 9] Testing inactive user protection...")
        user.is_active = False
        user.save()

        try:
            get_tokens_for_user(user)
            self.stdout.write(self.style.ERROR("❌ FAIL: Should not issue tokens for inactive user!"))
            return
        except Exception as e:
            self.stdout.write(self.style.SUCCESS(f"✅ Inactive user correctly rejected: {str(e)[:50]}..."))

        # Restore user
        user.is_active = True
        user.save()

        # Test 10: Fresh tokens after all tests
        self.stdout.write("\n[TEST 10] Issuing fresh tokens for final verification...")
        try:
            final_tokens = get_tokens_for_user(user)
            final_claims = decode_token(final_tokens['access'])

            if verbose:
                self.stdout.write(f"✅ Final access token JTI: {final_claims['jti'][:20]}...")
            self.stdout.write(f"✅ Contains username: {final_claims['username']}")
            self.stdout.write(f"✅ Contains email: {final_claims['email']}")
            self.stdout.write(f"✅ Contains full_name: {final_claims['full_name']}")

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Final token generation failed: {e}"))
            return

        # Success summary
        self.stdout.write("\n" + "=" * 60)
        self.stdout.write(self.style.SUCCESS("✅ ALL TESTS PASSED - JWT AUTHENTICATION IS PRODUCTION READY!"))
        self.stdout.write("=" * 60)

        self.stdout.write("\n📋 Summary:")
        self.stdout.write("✓ Custom claims (username, email, full_name) working")
        self.stdout.write("✓ Token rotation (one-time refresh) working")
        self.stdout.write("✓ Blacklist system (access + refresh) working")
        self.stdout.write("✓ Fresh claims on refresh working")
        self.stdout.write("✓ Inactive user protection working")
        self.stdout.write("✓ Reuse prevention working")
        self.stdout.write("✓ Logout revocation working")

        self.stdout.write(self.style.SUCCESS("\n🎉 Your JWT authentication is fully production-ready!"))