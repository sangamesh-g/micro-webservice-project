from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from uuid import uuid4
from .manager import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    email = models.EmailField(unique=True)
    username=models.CharField(unique=True, max_length=150)
    full_name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username", "full_name"]
    objects = UserManager()

    def __str__(self):
        return self.email

    def get_full_name(self):
        return self.full_name