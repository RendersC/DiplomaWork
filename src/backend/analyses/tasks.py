import requests
from celery import shared_task
from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import Analysis, Finding

Status = Analysis.Status


@shared_task(bind=True, max_retries=2)
def analyse(self, analysis_id):
    """Send the photo to the inference service and store the result (NFR-6: two retries)."""
    analysis = Analysis.objects.filter(pk=analysis_id).first()
    if analysis is None:  # deleted by the user while the job was waiting
        return
    Analysis.objects.filter(pk=analysis_id).update(status=Status.PROCESSING)
    try:
        with analysis.photo.open() as photo:
            response = requests.post(f"{settings.INFERENCE_URL}/detect",
                                     files={"image": photo.read()}, timeout=30)
        if response.status_code in (413, 415, 422):  # a retry would not help
            finish(analysis_id, Status.REJECTED, quality_reason="damaged")
            return
        response.raise_for_status()
        result = response.json()
    except Exception as error:
        if self.request.retries >= self.max_retries:
            finish(analysis_id, Status.FAILED)
            raise
        raise self.retry(exc=error, countdown=2 ** self.request.retries)
    ok = result["quality"]["ok"]
    finish(analysis_id, Status.DONE if ok else Status.REJECTED, result["findings"],
           quality_reason=result["quality"]["reason"] or "",
           model_version=result["model_version"], timings_ms=result.get("timings_ms", {}))


@transaction.atomic
def finish(analysis_id, status, findings=(), **fields):
    # The lock also covers a delete at this moment and a job that is delivered twice.
    analysis = Analysis.objects.select_for_update().filter(pk=analysis_id).first()
    if analysis is None:
        return
    analysis.findings.all().delete()
    Finding.objects.bulk_create(
        Finding(analysis=analysis, x=f["box"][0], y=f["box"][1], width=f["box"][2],
                height=f["box"][3], label=f["class"], confidence=f["confidence"])
        for f in findings)
    for name, value in fields.items():
        setattr(analysis, name, value)
    analysis.status, analysis.finished_at = status, timezone.now()
    analysis.save()
