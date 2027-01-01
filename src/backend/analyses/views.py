import logging

from django.conf import settings
from django.core.files.storage import storages
from django.db import IntegrityError
from django.db.models import Count
from kombu.exceptions import OperationalError
from rest_framework import generics, serializers, status
from rest_framework.exceptions import APIException, NotAuthenticated
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response

from .models import Analysis, Finding
from .tasks import analyse

logger = logging.getLogger(__name__)
SIGNATURES = (b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n")


class HasConsent(BasePermission):
    message = "Accept the terms and the disclaimer first."
    code = "consent_required"

    def has_permission(self, request, view):
        return request.method != "POST" or request.user.has_consent


class QueueUnavailable(APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "The service is busy. Please try again later."


class UploadSerializer(serializers.Serializer):
    photo = serializers.FileField()

    def validate_photo(self, photo):
        if photo.size > settings.MAX_PHOTO_BYTES:
            raise serializers.ValidationError("The photo is larger than 10 MB.")
        # The file name and the declared type can be anything, so the content is checked.
        if not photo.read(8).startswith(SIGNATURES):
            raise serializers.ValidationError("Only JPEG and PNG photos are supported.")
        photo.seek(0)
        return photo


class FindingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Finding
        fields = ["x", "y", "width", "height", "label", "confidence"]


class AnalysisSerializer(serializers.ModelSerializer):
    findings_count = serializers.IntegerField(read_only=True)
    photo_url = serializers.SerializerMethodField()

    class Meta:
        model = Analysis
        fields = ["id", "status", "quality_reason", "created_at", "finished_at",
                  "findings_count", "photo_url"]

    def get_photo_url(self, analysis):
        return storages["public"].url(analysis.photo.name)


class AnalysisDetailSerializer(AnalysisSerializer):
    findings = FindingSerializer(many=True)

    class Meta(AnalysisSerializer.Meta):
        fields = [*AnalysisSerializer.Meta.fields, "findings", "model_version"]


class OwnAnalyses:
    """Another user's analysis looks the same as a missing one: 404."""

    def get_queryset(self):
        # annotate() drops the default ordering of the model, so it is repeated here.
        return self.request.user.analyses.annotate(
            findings_count=Count("findings")).order_by("-created_at")


class AnalysisListView(OwnAnalyses, generics.ListAPIView):
    permission_classes = [IsAuthenticated, HasConsent]
    serializer_class = AnalysisSerializer

    def post(self, request):
        upload = UploadSerializer(data=request.data)
        upload.is_valid(raise_exception=True)
        analysis = Analysis(user=request.user, photo=upload.validated_data["photo"])
        try:
            analysis.save()
        except IntegrityError:  # the account was deleted during the upload
            delete_photo(analysis)
            raise NotAuthenticated
        try:
            analyse.delay(str(analysis.pk))
        except OperationalError:
            logger.exception("Job queue is unavailable")
            remove(analysis)
            raise QueueUnavailable
        return Response({"id": analysis.pk, "status": Analysis.Status.QUEUED},
                        status=status.HTTP_202_ACCEPTED)


class AnalysisDetailView(OwnAnalyses, generics.RetrieveDestroyAPIView):
    serializer_class = AnalysisDetailSerializer

    def get_queryset(self):
        return super().get_queryset().prefetch_related("findings")

    def perform_destroy(self, analysis):
        remove(analysis)


def delete_photo(analysis):
    analysis.photo.delete(save=False)


def remove(analysis):
    # The photo goes first: if the storage fails, the record stays and the user can try again.
    delete_photo(analysis)
    analysis.delete()
