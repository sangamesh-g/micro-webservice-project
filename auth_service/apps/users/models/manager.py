from django.contrib.auth.base_user import BaseUserManager


"""for creating users
Case 1️⃣: Why use models/ folder + manager.py
Use this when:
You have a custom User (AbstractBaseUser)
You care about auth correctness & security
You’re building microservices / production systems
Reasons (few words):
Separates data structure from creation rules
Required for Django auth (get_by_natural_key)
Ensures password hashing
Enables createsuperuser
Scales cleanly as models grow
Industry-standard for auth systems
Mental note:
Auth ≠ CRUD → needs a manager
Case 2️⃣: Why NOT use models/ folder + manager.py
Only acceptable when:
Simple CRUD app
No custom auth
Using Django’s default User
Prototyping / throwaway project
Reasons (few words):
Fewer files
Faster to write
No auth complexity
Risk:
Breaks immediately if auth becomes custom
"""
class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        
        username = extra_fields.get('username')
        if not username:
            raise ValueError("Username is required")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if not extra_fields.get("is_staff"):
            raise ValueError("Superuser must have is_staff=True")

        return self.create_user(email, password, **extra_fields)
