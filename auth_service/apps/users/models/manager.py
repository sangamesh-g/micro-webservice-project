from django.contrib.auth.base_user import BaseUserManager


"""
Auth models are not just data → they define identity and security rules.
models.py defines structure, not how users are created safely.
UserManager defines creation semantics (password hashing, normalization, superuser rules).
Django cannot infer auth rules automatically when you override User.
createsuperuser, login, and JWT depend on the manager, not the model.
Separating manager.py keeps security logic isolated, testable, and auditable.
This is mandatory when using AbstractBaseUser — not a style choice.
"""
class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")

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
