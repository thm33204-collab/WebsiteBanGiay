"""Accounts views/viewsets — auth and profile API endpoints."""
from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from drf_spectacular.utils import extend_schema, extend_schema_view

from .models import User, Address
from .serializers import (
    UserRegistrationSerializer, LoginSerializer, UserMeSerializer,
    AddressSerializer, ChangePasswordSerializer, ForgotPasswordSerializer,
    ResetPasswordSerializer, UserSerializer
)
from . import services


class AuthRateThrottle(AnonRateThrottle):
    scope = 'auth'


@extend_schema(tags=['Auth'])
@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([AuthRateThrottle])
def register_view(request):
    """Register a new customer account."""
    serializer = UserRegistrationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    tokens = services.generate_tokens_for_user(user)
    return Response({
        'message': 'Đăng ký thành công. Vui lòng kiểm tra email để xác nhận tài khoản.',
        'tokens': tokens,
        'user': UserSerializer(user, context={'request': request}).data,
    }, status=status.HTTP_201_CREATED)


@extend_schema(tags=['Auth'])
@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([AuthRateThrottle])
def login_view(request):
    """Login with email and password, returns JWT tokens."""
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.validated_data['user']
    tokens = services.generate_tokens_for_user(user)
    # Merge guest cart if session key provided
    guest_session_key = request.data.get('guest_session_key')
    if guest_session_key:
        services.merge_guest_cart(guest_session_key, user)
    return Response({
        'tokens': tokens,
        'user': UserSerializer(user, context={'request': request}).data,
    })


@extend_schema(tags=['Auth'])
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """Logout by blacklisting the refresh token."""
    try:
        refresh_token = request.data.get('refresh')
        if not refresh_token:
            return Response({'error': {'message': 'Refresh token là bắt buộc.'}}, status=status.HTTP_400_BAD_REQUEST)
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({'message': 'Đăng xuất thành công.'})
    except TokenError as e:
        return Response({'error': {'message': str(e)}}, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Auth'])
@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def me_view(request):
    """Get or update the current authenticated user's profile."""
    if request.method == 'GET':
        serializer = UserMeSerializer(request.user, context={'request': request})
        return Response(serializer.data)
    serializer = UserMeSerializer(request.user, data=request.data, partial=True, context={'request': request})
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@extend_schema(tags=['Auth'])
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password_view(request):
    """Change authenticated user's password."""
    serializer = ChangePasswordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = request.user
    if not user.check_password(serializer.validated_data['old_password']):
        return Response(
            {'error': {'message': 'Mật khẩu hiện tại không đúng.'}},
            status=status.HTTP_400_BAD_REQUEST
        )
    user.set_password(serializer.validated_data['new_password'])
    user.save(update_fields=['password'])
    return Response({'message': 'Mật khẩu đã được thay đổi thành công.'})


@extend_schema(tags=['Auth'])
@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([AuthRateThrottle])
def forgot_password_view(request):
    """Send password reset email."""
    serializer = ForgotPasswordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    services.initiate_password_reset(serializer.validated_data['email'])
    return Response({'message': 'Nếu email tồn tại, bạn sẽ nhận được link đặt lại mật khẩu.'})


@extend_schema(tags=['Auth'])
@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password_view(request):
    """Reset password using token from email."""
    serializer = ResetPasswordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    success, message = services.reset_password(
        serializer.validated_data['token'],
        serializer.validated_data['new_password']
    )
    if success:
        return Response({'message': message})
    return Response({'error': {'message': message}}, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(tags=['Auth'])
@api_view(['POST'])
@permission_classes([AllowAny])
def verify_email_view(request):
    """Verify email address with token."""
    token = request.data.get('token')
    if not token:
        return Response({'error': {'message': 'Token là bắt buộc.'}}, status=status.HTTP_400_BAD_REQUEST)
    success, message = services.verify_email(token)
    if success:
        return Response({'message': message})
    return Response({'error': {'message': message}}, status=status.HTTP_400_BAD_REQUEST)


# ── Address Views ─────────────────────────────────────────────────────────

class AddressListCreateView(generics.ListCreateAPIView):
    """List and create addresses for the current user."""
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user).order_by('-is_default', '-created_at')


class AddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a specific address."""
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)
