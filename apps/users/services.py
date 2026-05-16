from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.conf import settings

User = get_user_model()

class UserService:
    @staticmethod
    def register_user(validated_data: dict) -> User:
        return User.objects.create_user(**validated_data)
    
    @staticmethod
    def login_user(request, user: User) -> None:
        login(request, user)
    
    @staticmethod
    def logout_user(request) -> None:
        logout(request)
    
    @staticmethod
    def send_password_reset_email(email: str, request) -> None:
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            # We don't need to show if account is exist
            return

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)

        reset_url = (
            f"{request.scheme}://{request.get_host()}"
            f"/api/auth/password-reset/confirm/{uid}/{token}/"
        )

        send_mail(
            subject='Password Reset — Location Map',
            message=f'For reset password click link:\n\n{reset_url}',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
    
    @staticmethod
    def confirm_password_reset(uid: str, token: str, new_password: str) -> bool:
        try:
            user_pk = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_pk)
        except (User.DoesNotExist, ValueError, TypeError):
            return False

        if not default_token_generator.check_token(user, token):
            return False

        user.set_password(new_password)
        user.save()
        return True