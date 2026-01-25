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
    
    # Role-Based Access Control
    roles = models.ManyToManyField('Role', blank=True, related_name='users')

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username", "full_name"]
    objects = UserManager()

    def __str__(self):
        return self.email

    def get_full_name(self):
        return self.full_name
    
    # Authorization methods
    def get_all_permissions(self):
        """Get all permissions from all assigned roles"""
        permissions = set()
        for role in self.roles.filter(is_active=True):
            permissions.update(role.permission_list)
        return list(permissions)
    
    def has_role(self, role_name):
        """Check if user has a specific role"""
        return self.roles.filter(name=role_name, is_active=True).exists()
    
    def has_permission(self, permission_name):
        """Check if user has a specific permission through their roles"""
        for role in self.roles.filter(is_active=True):
            if role.has_permission(permission_name):
                return True
        return False
    
    def assign_role(self, role_name):
        """Assign a role to the user"""
        from .role import Role
        try:
            role = Role.objects.get(name=role_name, is_active=True)
            self.roles.add(role)
        except Role.DoesNotExist:
            pass
    
    def remove_role(self, role_name):
        """Remove a role from the user"""
        from .role import Role
        try:
            role = Role.objects.get(name=role_name)
            self.roles.remove(role)
        except Role.DoesNotExist:
            pass