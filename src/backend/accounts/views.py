from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from rest_framework import generics, serializers, status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.serializers import TokenRefreshSerializer

from analyses.views import delete_photo

from .models import User


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, max_length=128)

    def validate_email(self, value):
        value = value.lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("An account with this e-mail already exists.")
        return value

    def validate(self, data):
        try:
            validate_password(data["password"], User(email=data["email"]))
        except ValidationError as error:
            raise serializers.ValidationError({"password": error.messages})
        return data

    def create(self, data):
        return User.objects.create_user(**data)


class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = RegisterSerializer


class ConsentView(APIView):
    """GET: is the current version accepted? POST: accept it (FR-2)."""

    def get(self, request):
        return Response({"version": settings.CONSENT_VERSION, "accepted": request.user.has_consent})

    def post(self, request):
        request.user.consents.get_or_create(version=settings.CONSENT_VERSION)
        return self.get(request)


class RefreshSerializer(TokenRefreshSerializer):
    """simplejwt 5.5 answers 500 when the account of the token is deleted; it must be 401."""

    def validate(self, attrs):
        try:
            return super().validate(attrs)
        except User.DoesNotExist:
            raise AuthenticationFailed


class DeleteAccountSerializer(serializers.Serializer):
    password = serializers.CharField(max_length=128, trim_whitespace=False)

    def validate_password(self, value):
        if not self.context["request"].user.check_password(value):
            raise serializers.ValidationError("The password is wrong.")
        return value


class AccountView(APIView):
    """DELETE: remove the account, its consents, analyses and photos (FR-17)."""

    def delete(self, request):
        DeleteAccountSerializer(data=request.data, context={"request": request}).is_valid(
            raise_exception=True)
        with transaction.atomic():
            # The lock makes a parallel upload wait, so its photo cannot be missed here.
            user = User.objects.select_for_update().filter(pk=request.user.pk).first()
            if user is not None:
                # If the storage fails, the records stay and the user can try again.
                for analysis in user.analyses.all():
                    delete_photo(analysis)
                user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
