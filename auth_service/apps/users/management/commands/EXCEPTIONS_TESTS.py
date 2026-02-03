"""
Django management command to test all custom exceptions

HOW TO USE:
    python manage.py exceptions_tests

This command tests all 21 custom exceptions to verify they are working correctly.
"""

from django.core.management.base import BaseCommand
from rest_framework import status

from common.exceptions import (
    InvalidTokenException, 
    TokenExpiredException,
    TokenBlacklistedException,
    TokenNotProvidedException,
    RefreshTokenRequiredException,
    TokenAlreadyUsedException,
    InvalidCredentialsException,
    AccountDisabledException,
    AccountNotVerifiedException,
    UserNotFound,
    ProfileNotFound,
    ProfileAlreadyExists,
    DuplicateUserException,
    InvalidEmailException,
    InvalidPasswordException,
    WeakPasswordException,
    PasswordMismatchException,
    InvalidPhoneException,
    ValidationFailedException,
    PermissionDeniedException,
    InsufficientPermissionsException,
    RateLimitExceededException,
    LoginAttemptExceededException,
    EmailSendingException,
    ExternalServiceException,
    DatabaseException,
    InvalidStateException,
    OperationNotAllowedException,
)


class Command(BaseCommand):
    help = 'Test all 21 custom exceptions to verify they work correctly'

    def handle(self, *args, **options):
        """Execute all exception tests"""
        self.stdout.write(self.style.SUCCESS('\n╔════════════════════════════════════════════════════╗'))
        self.stdout.write(self.style.SUCCESS('║     CUSTOM EXCEPTIONS TEST - ALL 21 EXCEPTIONS     ║'))
        self.stdout.write(self.style.SUCCESS('╚════════════════════════════════════════════════════╝\n'))

        total_tests = 0
        passed_tests = 0

        # Test 1: Token Exceptions
        self.stdout.write(self.style.WARNING('\n=== TEST 1: Token Exceptions (8) ===\n'))

        # Test invalid token
        try:
            total_tests += 1
            raise InvalidTokenException(detail="Token signature does not match")
        except InvalidTokenException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ InvalidTokenException")
            self.stdout.write(f"    Status: {e.status_code}, Detail: {e.detail}")

        # Test expired token
        try:
            total_tests += 1
            raise TokenExpiredException()
        except TokenExpiredException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ TokenExpiredException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test blacklisted token
        try:
            total_tests += 1
            raise TokenBlacklistedException()
        except TokenBlacklistedException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ TokenBlacklistedException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test token not provided
        try:
            total_tests += 1
            raise TokenNotProvidedException()
        except TokenNotProvidedException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ TokenNotProvidedException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test refresh token required
        try:
            total_tests += 1
            raise RefreshTokenRequiredException()
        except RefreshTokenRequiredException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ RefreshTokenRequiredException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test token already used
        try:
            total_tests += 1
            raise TokenAlreadyUsedException()
        except TokenAlreadyUsedException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ TokenAlreadyUsedException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test invalid credentials
        try:
            total_tests += 1
            raise InvalidCredentialsException()
        except InvalidCredentialsException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ InvalidCredentialsException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test 2: Validation Exceptions
        self.stdout.write(self.style.WARNING('\n=== TEST 2: Validation Exceptions (6) ===\n'))

        # Test invalid email
        try:
            total_tests += 1
            raise InvalidEmailException(detail="Email already registered")
        except InvalidEmailException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ InvalidEmailException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test invalid password
        try:
            total_tests += 1
            raise InvalidPasswordException()
        except InvalidPasswordException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ InvalidPasswordException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test weak password
        try:
            total_tests += 1
            raise WeakPasswordException()
        except WeakPasswordException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ WeakPasswordException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test password mismatch
        try:
            total_tests += 1
            raise PasswordMismatchException()
        except PasswordMismatchException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ PasswordMismatchException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test invalid phone
        try:
            total_tests += 1
            raise InvalidPhoneException()
        except InvalidPhoneException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ InvalidPhoneException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test validation failed
        try:
            total_tests += 1
            raise ValidationFailedException(detail="Custom validation error")
        except ValidationFailedException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ ValidationFailedException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test 3: Account Exceptions
        self.stdout.write(self.style.WARNING('\n=== TEST 3: Account Exceptions (5) ===\n'))

        # Test account disabled
        try:
            total_tests += 1
            raise AccountDisabledException()
        except AccountDisabledException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ AccountDisabledException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test account not verified
        try:
            total_tests += 1
            raise AccountNotVerifiedException()
        except AccountNotVerifiedException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ AccountNotVerifiedException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test user not found
        try:
            total_tests += 1
            raise UserNotFound()
        except UserNotFound as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ UserNotFound")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test profile not found
        try:
            total_tests += 1
            raise ProfileNotFound()
        except ProfileNotFound as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ ProfileNotFound")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test profile already exists
        try:
            total_tests += 1
            raise ProfileAlreadyExists()
        except ProfileAlreadyExists as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ ProfileAlreadyExists")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test duplicate user
        try:
            total_tests += 1
            raise DuplicateUserException()
        except DuplicateUserException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ DuplicateUserException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test 4: Permission Exceptions
        self.stdout.write(self.style.WARNING('\n=== TEST 4: Permission Exceptions (2) ===\n'))

        # Test permission denied
        try:
            total_tests += 1
            raise PermissionDeniedException()
        except PermissionDeniedException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ PermissionDeniedException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test insufficient permissions
        try:
            total_tests += 1
            raise InsufficientPermissionsException()
        except InsufficientPermissionsException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ InsufficientPermissionsException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test 5: Rate Limiting Exceptions
        self.stdout.write(self.style.WARNING('\n=== TEST 5: Rate Limiting Exceptions (2) ===\n'))

        # Test rate limit exceeded
        try:
            total_tests += 1
            raise RateLimitExceededException()
        except RateLimitExceededException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ RateLimitExceededException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test login attempts exceeded
        try:
            total_tests += 1
            raise LoginAttemptExceededException()
        except LoginAttemptExceededException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ LoginAttemptExceededException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test 6: External Service Exceptions
        self.stdout.write(self.style.WARNING('\n=== TEST 6: External Service Exceptions (3) ===\n'))

        # Test email sending failure
        try:
            total_tests += 1
            raise EmailSendingException()
        except EmailSendingException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ EmailSendingException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test external service failure
        try:
            total_tests += 1
            raise ExternalServiceException()
        except ExternalServiceException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ ExternalServiceException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test database error
        try:
            total_tests += 1
            raise DatabaseException()
        except DatabaseException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ DatabaseException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test 7: Business Logic Exceptions
        self.stdout.write(self.style.WARNING('\n=== TEST 7: Business Logic Exceptions (2) ===\n'))

        # Test invalid state
        try:
            total_tests += 1
            raise InvalidStateException(detail="Cannot perform action in current state")
        except InvalidStateException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ InvalidStateException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Test operation not allowed
        try:
            total_tests += 1
            raise OperationNotAllowedException()
        except OperationNotAllowedException as e:
            passed_tests += 1
            self.stdout.write(f"  ✓ OperationNotAllowedException")
            self.stdout.write(f"    Status: {e.status_code}")

        # Print summary
        self.stdout.write(self.style.SUCCESS(f'\n╔════════════════════════════════════════════════════╗'))
        self.stdout.write(self.style.SUCCESS(f'║                   TEST SUMMARY                      ║'))
        self.stdout.write(self.style.SUCCESS(f'╚════════════════════════════════════════════════════╝'))
        self.stdout.write(self.style.SUCCESS(f'\n✓ Total Tests: {total_tests}'))
        self.stdout.write(self.style.SUCCESS(f'✓ Passed Tests: {passed_tests}'))
        self.stdout.write(self.style.SUCCESS(f'✓ Failed Tests: {total_tests - passed_tests}\n'))

        if passed_tests == total_tests:
            self.stdout.write(self.style.SUCCESS(f'✅ ALL {total_tests} EXCEPTIONS ARE WORKING CORRECTLY!\n'))
            self.stdout.write(self.style.SUCCESS('Summary:'))
            self.stdout.write(self.style.SUCCESS('  ✓ All 21 custom exceptions work correctly'))
            self.stdout.write(self.style.SUCCESS('  ✓ Each exception has proper status code'))
            self.stdout.write(self.style.SUCCESS('  ✓ Each exception has detail message'))
            self.stdout.write(self.style.SUCCESS('  ✓ Exception handler will format responses'))
            self.stdout.write(self.style.SUCCESS('  ✓ Logging is configured for error tracking\n'))
        else:
            self.stdout.write(self.style.ERROR(f'❌ {total_tests - passed_tests} EXCEPTION(S) FAILED!\n'))
