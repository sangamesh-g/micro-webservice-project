from django.db import models


class Permission(models.Model):
    """
    Permission model for RBAC (Role-Based Access Control)
    
    Examples:
    - users.view: Can view user profiles
    - users.create: Can create new users
    - users.edit: Can edit user profiles
    - users.delete: Can delete users
    - admin.access: Can access admin panel
    """
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    resource = models.CharField(max_length=50)  # e.g., 'users', 'orders', 'admin'
    '''
    resorce could be of models,task,features(billing,analytics,notification,settings) etc,custom resources like 'admin', 'dashboard' can also be used
    '''
    action = models.CharField(max_length=50)    # e.g., 'view', 'create', 'edit', 'delete','approve' and so on which are relevant to the resource 
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_permissions'
        ordering = ['resource', 'action']
        unique_together = ['resource', 'action']
        
    def __str__(self):
        return f"{self.resource}.{self.action}"
    
    def save(self, *args, **kwargs):
        # Auto-generate name from resource and action
        if not self.name:
            self.name = f"{self.resource}.{self.action}"
        super().save(*args, **kwargs)
