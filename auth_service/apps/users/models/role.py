from django.db import models


class Role(models.Model):
    """
    Role model for RBAC (Role-Based Access Control)
    
    Examples:
    - admin: Full system access
    - user: Limited access to own resources
    - moderator: Can moderate content
    """
    
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    # All Permissions for this role
    permissions = models.ManyToManyField('Permission', blank=True, related_name='roles')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_roles'
        ordering = ['name']
        
    def __str__(self):
        return self.name
    
    @property
    def permission_list(self):
        """Get list of permission names for this role"""
        return list(self.permissions.values_list('name', flat=True))
    
    def has_permission(self, permission_name):
        """Check if this role has a specific permission"""
        return self.permissions.filter(name=permission_name, is_active=True).exists()
    
    """
    using in views .has_permission('users.view') returns True/False

    also can create decorator for checking permissions in views like below:
    def permission_required(permission_name):
        def decorator(view_func):
            def wrapper(request, *args, **kwargs):
                if request.user.has_permission(permission_name):
                    return view_func(request, *args, **kwargs)
    """
