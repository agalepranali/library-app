"""
Admin Permission Decorators and Utilities

Provides consistent permission checking across all admin endpoints.
"""

from rest_framework.response import Response
from rest_framework import status
from functools import wraps


def admin_required(view_func):
    """
    Decorator to restrict endpoint access to admin users only.
    
    Usage:
        @admin_required
        def admin_only_view(request):
            ...
    """
    @wraps(view_func)
    def wrapper(self, request, *args, **kwargs):
        user = request.user
        role = getattr(user, 'role', 'guest')
        
        # Check if user is admin or staff
        if role != 'admin' and not user.is_staff:
            return Response(
                {
                    'error': 'Permission denied.',
                    'message': 'Only administrators can access this resource.',
                    'code': 'ADMIN_PERMISSION_DENIED'
                },
                status=status.HTTP_403_FORBIDDEN
            )
        
        return view_func(self, request, *args, **kwargs)
    
    return wrapper


def role_required(*allowed_roles):
    """
    Decorator to restrict endpoint access to specific roles.
    
    Usage:
        @role_required('admin', 'teacher')
        def teacher_admin_view(request):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(self, request, *args, **kwargs):
            user = request.user
            role = getattr(user, 'role', 'guest')
            is_staff = user.is_staff if hasattr(user, 'is_staff') else False
            
            if role not in allowed_roles and not is_staff:
                return Response(
                    {
                        'error': 'Permission denied.',
                        'message': f'This action requires one of these roles: {", ".join(allowed_roles)}',
                        'code': 'ROLE_PERMISSION_DENIED'
                    },
                    status=status.HTTP_403_FORBIDDEN
                )
            
            return view_func(self, request, *args, **kwargs)
        
        return wrapper
    
    return decorator


def validate_required_fields(required_fields):
    """
    Decorator to validate that required fields are present in request data.
    
    Usage:
        @validate_required_fields(['name', 'email'])
        def create_user_view(request):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(self, request, *args, **kwargs):
            missing_fields = []
            
            for field in required_fields:
                if field not in request.data or not request.data.get(field):
                    missing_fields.append(field)
            
            if missing_fields:
                return Response(
                    {
                        'error': 'Missing required fields.',
                        'missing_fields': missing_fields,
                        'code': 'VALIDATION_ERROR'
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            return view_func(self, request, *args, **kwargs)
        
        return wrapper
    
    return decorator


class BaseAdminMixin:
    """
    Mixin class that provides common admin functionality.
    """
    
    @staticmethod
    def is_admin(user):
        """Check if user has admin privileges."""
        return user.is_staff or getattr(user, 'role', 'guest') == 'admin'
    
    @staticmethod
    def has_role(user, *roles):
        """Check if user has any of the specified roles."""
        user_role = getattr(user, 'role', 'guest')
        return user.is_staff or user_role in roles
    
    @staticmethod
    def get_user_role(user):
        """Get clean user role string."""
        role = getattr(user, 'role', 'student')
        if user.is_staff and role == 'student':
            return 'admin'
        return role
    
    def permission_denied_response(self, message="Permission denied."):
        """Return a standardized permission denied response."""
        return Response(
            {
                'error': 'Permission denied.',
                'message': message,
                'code': 'PERMISSION_DENIED'
            },
            status=status.HTTP_403_FORBIDDEN
        )
    
    def validation_error_response(self, message, errors=None):
        """Return a standardized validation error response."""
        response_data = {
            'error': 'Validation error.',
            'message': message,
            'code': 'VALIDATION_ERROR'
        }
        if errors:
            response_data['errors'] = errors
        
        return Response(response_data, status=status.HTTP_400_BAD_REQUEST)
    
    def not_found_response(self, resource_name="Resource"):
        """Return a standardized not found response."""
        return Response(
            {
                'error': f'{resource_name} not found.',
                'code': 'NOT_FOUND'
            },
            status=status.HTTP_404_NOT_FOUND
        )
    
    def success_response(self, message, data=None, status_code=status.HTTP_200_OK):
        """Return a standardized success response."""
        response_data = {
            'success': True,
            'message': message
        }
        if data:
            response_data.update(data)
        
        return Response(response_data, status=status_code)


class PermissionDenied(Exception):
    """Custom exception for permission denied scenarios."""
    def __init__(self, message="Permission denied."):
        self.message = message
        super().__init__(self.message)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    def __init__(self, message, errors=None):
        self.message = message
        self.errors = errors or {}
        super().__init__(self.message)
