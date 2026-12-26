from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework import generics, serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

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
