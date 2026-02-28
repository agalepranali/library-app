"""
REST API Views for Authentication & User Profile
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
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

        return Response({
            'token': token.key,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': getattr(user, 'role', 'student'),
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
        users = User.objects.all().values(
            'id', 'username', 'email', 'first_name', 'last_name', 'role', 'is_active'
        )
        return Response(list(users))
