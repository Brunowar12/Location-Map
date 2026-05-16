from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserDetailSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
)
from .services import UserService


class RegisterView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserDetailSerializer(user).data, status=status.HTTP_201_CREATED)



class LoginView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        UserService.login_user(request, user)
        return Response(UserDetailSerializer(user).data, status=status.HTTP_200_OK)



class LogoutView(APIView):
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        UserService.logout_user(request)
        return Response({'detail': 'Succeed logout'}, status=status.HTTP_200_OK)



class MeView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        return Response(UserDetailSerializer(request.user).data, status=status.HTTP_200_OK)
    
    def patch(self, request):
        serializer = UserDetailSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)



class PasswordResetRequestView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        UserService.send_password_reset_email(email=serializer.validated_data['email'], request=request)
        return Response({'detail': 'If email is exists - the message has been sent'}, status=status.HTTP_200_OK)



class PasswordResetConfirmView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request, uid, token):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        success = UserService.confirm_password_reset(uid=uid, token=token, new_password=serializer.validated_data['new_password'])
    
        if not success:
            return Response({'detail': 'Non valid or expired link'}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'detail': 'Your password has been successfully changed'}, status=status.HTTP_200_OK)
