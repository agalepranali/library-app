"""
REST API Views for Authentication & User Profile
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.utils import timezone
from .models import User


class LoginAPIView(APIView):
    """
    POST /api/auth/login/
    Body: { "username": "...", "password": "..." }
    Returns: { "token": "...", "user": {...} }
    """
    permission_classes = [AllowAny]

    def post(self, request):
        username_or_email = request.data.get('username', '').strip()
        password = request.data.get('password', '').strip()

        if not username_or_email or not password:
            return Response(
                {'error': 'Username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Try authenticating directly (username)
        user = authenticate(request, username=username_or_email, password=password)

        # Fallback: look up by email
        if user is None:
            try:
                user_obj = User.objects.get(email=username_or_email)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                user = None

        if user is None:
            return Response(
                {'error': 'Invalid username/email or password.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.is_active:
            return Response(
                {'error': 'Account is disabled.'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Get or create token
        token, _ = Token.objects.get_or_create(user=user)

        user_role = getattr(user, 'role', 'student')
        if (user.is_staff or user.is_superuser) and user_role == 'student':
            user_role = 'admin'

        return Response({
            'token': token.key,
            'user': {
                'id': str(user.id),
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user_role,
                'is_staff': user.is_staff,
            }
        })


class LogoutAPIView(APIView):
    """
    POST /api/auth/logout/
    Deletes the user's auth token.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            request.user.auth_token.delete()
        except Exception:
            pass
        return Response({'message': 'Logged out successfully.'})


class UserProfileAPIView(APIView):
    """
    GET  /api/users/profile/  - get profile
    PATCH /api/users/profile/ - update profile
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': getattr(user, 'role', 'student'),
            'phone': getattr(user, 'phone', ''),
            'address': getattr(user, 'address', ''),
            'date_joined': user.date_joined,
            'is_staff': user.is_staff,
        })

    def patch(self, request):
        user = request.user
        allowed_fields = ['first_name', 'last_name', 'email', 'phone', 'address']
        for field in allowed_fields:
            if field in request.data:
                setattr(user, field, request.data[field])
        user.save()
        return Response({'message': 'Profile updated successfully.'})


class UserListAPIView(APIView):
    """
    GET /api/users/  - admin only, list all users
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not request.user.is_staff and getattr(request.user, 'role', '') != 'admin':
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        
        users = User.objects.all().order_by('-date_joined')
        data = []
        for u in users:
            data.append({
                'id': str(u.id),
                'username': u.username,
                'email': u.email,
                'first_name': u.first_name,
                'last_name': u.last_name,
                'role': u.role,
                'is_active': u.is_active,
                'date_joined': u.date_joined
            })
        return Response(data)

    def post(self, request):
        if not request.user.is_staff and getattr(request.user, 'role', '') != 'admin':
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        
        username = request.data.get('username')
        email = request.data.get('email')
        password = request.data.get('password')
        role = request.data.get('role', 'student')
        first_name = request.data.get('first_name', '')
        last_name = request.data.get('last_name', '')
        
        if not username or not password:
            return Response({'error': 'Username and password are required.'}, status=status.HTTP_400_BAD_REQUEST)
        
        if User.objects.filter(username=username).exists():
            return Response({'error': 'Username already exists.'}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                role=role,
                first_name=first_name,
                last_name=last_name
            )
            return Response({
                'message': 'User created successfully.',
                'user': {
                    'id': str(user.id),
                    'username': user.username,
                    'email': user.email,
                    'role': user.role
                }
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class UserDetailAPIView(APIView):
    """
    PATCH /api/users/<user_id>/ - update user
    DELETE /api/users/<user_id>/ - delete user
    """
    permission_classes = [IsAuthenticated]

    def _is_admin(self, request):
        return request.user.is_staff or getattr(request.user, 'role', '') == 'admin'

    def patch(self, request, user_id):
        if not self._is_admin(request):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        allowed_fields = ['first_name', 'last_name', 'email', 'role', 'is_active', 'username']

        # If frontend sends 'name', parse it into first and last name
        if 'name' in request.data:
            name_parts = request.data['name'].strip().split(' ', 1)
            user.first_name = name_parts[0]
            if len(name_parts) > 1:
                user.last_name = name_parts[1]
            else:
                user.last_name = ''

        for field in allowed_fields:
            if field in request.data:
                setattr(user, field, request.data[field])

        # Handle password update separately (must use set_password to hash it)
        new_password = request.data.get('password', '').strip()
        if new_password:
            if len(new_password) < 6:
                return Response({'error': 'Password must be at least 6 characters.'}, status=status.HTTP_400_BAD_REQUEST)
            user.set_password(new_password)

        user.save()
        return Response({
            'message': 'User updated successfully.',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role,
                'is_active': user.is_active
            }
        })

    def delete(self, request, user_id):
        if not self._is_admin(request):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        if user.id == request.user.id:
            return Response({'error': 'Cannot delete your own account.'}, status=status.HTTP_400_BAD_REQUEST)

        user.delete()
        return Response({'message': 'User deleted successfully.'})
