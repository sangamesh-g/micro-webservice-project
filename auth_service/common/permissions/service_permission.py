from rest_framework.permissions import BasePermission
from django.contrib.auth import get_user_model

User = get_user_model()


class HasRole(BasePermission):
    """
    Permission class to check if user has a specific role
    
    Usage in views:
    permission_classes = [IsAuthenticated, HasRole]
    required_role = 'admin'
    """
    
    def has_permission(self, request, view):
        # Must be authenticated first
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Check for required_role attribute on the view
        required_role = getattr(view, 'required_role', None)
        if not required_role:
            return True  # No role required
        
        return request.user.has_role(required_role)


class HasPermission(BasePermission):
    """
    Permission class to check if user has a specific permission
    
    Usage in views:
    permission_classes = [IsAuthenticated, HasPermission]
    required_permission = 'users.view'
    """
    
    def has_permission(self, request, view):
        # Must be authenticated first
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Check for required_permission attribute on the view
        required_permission = getattr(view, 'required_permission', None)
        if not required_permission:
            return True  # No permission required
        
        return request.user.has_permission(required_permission)


class IsAdminOrOwner(BasePermission):
    """
    Permission class to allow access if user is admin or owns the resource
    
    Usage in views:
    permission_classes = [IsAuthenticated, IsAdminOrOwner]
    """
    
    def has_permission(self, request, view):
        # Must be authenticated first
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Admin users have full access
        if request.user.has_role('admin'):
            return True
        
        return True  # Allow access for object-level permission check
    
    def has_object_permission(self, request, view, obj):
        # Admin users have full access
        if request.user.has_role('admin'):
            return True
        
        # Check if user owns the object
        # Assumes object has a 'user' field or is the user object itself
        if hasattr(obj, 'user'):
            return obj.user == request.user
        elif isinstance(obj, User):
            return obj == request.user
        
        return False


class ResourcePermission(BasePermission):
    """
    Dynamic permission class based on resource and action
    
    Automatically determines required permission based on:
    - HTTP method (GET=view, POST=create, PUT/PATCH=edit, DELETE=delete)
    - View's resource_name attribute
    
    Usage in views:
    permission_classes = [IsAuthenticated, ResourcePermission]
    resource_name = 'users'  # Will require 'users.view', 'users.create', etc.
    """
    
    def has_permission(self, request, view):
        # Must be authenticated first
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Get resource name from view
        resource_name = getattr(view, 'resource_name', None)
        if not resource_name:
            return True  # No resource specified
        
        # Map HTTP methods to actions
        method_action_map = {
            'GET': 'view',
            'POST': 'create',
            'PUT': 'edit',
            'PATCH': 'edit',
            'DELETE': 'delete',
        }
        
        action = method_action_map.get(request.method)
        if not action:
            return False  # Unknown method
        
        required_permission = f"{resource_name}.{action}"
        return request.user.has_permission(required_permission)
