"""
Permission management utilities and decorators for RBAC
functions,decorators and mixins to enforce permissions in views.
"""

from functools import wraps
from django.http import JsonResponse
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema


def user_has_permission(user, resource, action):
    """
    Check if a user has a specific permission through their roles.
    
    Args:
        user: Django User instance
        resource: String representing the resource (e.g., 'users', 'orders')
        action: String representing the action (e.g., 'view', 'edit', 'delete')
    
    Returns:
        bool: True if user has permission, False otherwise
    """
    if not user.is_authenticated:
        return False
    
    # Check if user has permission through their roles
    return user.roles.filter(
        permissions__resource=resource,
        permissions__action=action,
        permissions__is_active=True,
        is_active=True
    ).exists()


def permission_required(resource, action):
    """
    Decorator to require specific permissions for view access.
    
    Args:
        resource: String representing the resource
        action: String representing the action
    
    Usage:
        @permission_required('users', 'edit')
        def my_view(request):
            return Response({'message': 'You have permission!'})
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not hasattr(request, 'user') or not request.user.is_authenticated:
                return Response(
                    {'detail': 'Authentication required'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            if not user_has_permission(request.user, resource, action):
                return Response(
                    {'detail': f'Permission denied. Required: {resource}.{action}'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


class PermissionMixin:
    """
    Mixin to add permission checking to class-based views.
    
    Usage:
        class MyView(PermissionMixin, APIView):
            required_permissions = [('users', 'view')]
            
            def get(self, request):
                return Response({'message': 'You have permission!'})
    """
    required_permissions = []
    
    def check_permissions(self, request):
        """Check if user has required permissions"""
        if not request.user.is_authenticated:
            return False, 'Authentication required'
        
        for resource, action in self.required_permissions:
            if not user_has_permission(request.user, resource, action):
                return False, f'Permission denied. Required: {resource}.{action}'
        
        return True, None
    
    def dispatch(self, request, *args, **kwargs):
        """Override dispatch to check permissions before processing request"""
        has_permission, error_message = self.check_permissions(request)
        
        if not has_permission:
            if 'Authentication required' in error_message:
                return Response(
                    {'detail': error_message},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            else:
                return Response(
                    {'detail': error_message},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        return super().dispatch(request, *args, **kwargs)