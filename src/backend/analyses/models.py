import uuid

from django.conf import settings
from django.db import models


def photo_key(analysis, _filename):
    # The original file name may contain personal data, so it is not used.
    return f"{analysis.pk}"


class Analysis(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued"
        PROCESSING = "processing"
        DONE = "done"
        REJECTED = "rejected"  # the photo is unusable, see quality_reason
        FAILED = "failed"      # our error, the user may try again

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.CASCADE, related_name="analyses")
    photo = models.FileField(upload_to=photo_key)
    status = models.CharField(max_length=10, choices=Status, default=Status.QUEUED)
    quality_reason = models.CharField(max_length=30, blank=True)
    model_version = models.CharField(max_length=40, blank=True)
    timings_ms = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "analyses"
        indexes = [models.Index(fields=["user", "-created_at"])]


class Finding(models.Model):
    """A region with visual signs of caries, in pixels of the photo."""

    analysis = models.ForeignKey(Analysis, models.CASCADE, related_name="findings")
    x = models.PositiveIntegerField()
    y = models.PositiveIntegerField()
    width = models.PositiveIntegerField()
    height = models.PositiveIntegerField()
    label = models.CharField(max_length=30)
    confidence = models.FloatField()

    class Meta:
        ordering = ["-confidence", "id"]
