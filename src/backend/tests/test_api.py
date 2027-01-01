import io

import pytest
import requests
from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.files.storage import default_storage, storages
from django.db import IntegrityError
from kombu.exceptions import OperationalError
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken
from storages.backends.s3 import S3Storage

from accounts.models import Consent, User
from analyses import tasks
from analyses.models import Analysis, Finding

pytestmark = pytest.mark.django_db
PASSWORD = "Correct-horse-7"
JPEG = b"\xff\xd8\xff" + b"0" * 100
FINDINGS = {
    "quality": {"ok": True, "reason": None}, "model_version": "sha256:abc",
    "findings": [{"box": [1, 2, 30, 40], "class": "caries", "confidence": 0.4},
                 {"box": [5, 6, 70, 80], "class": "caries", "confidence": 0.9}],
    "timings_ms": {"inference": 50},
}
BLURRY = {"quality": {"ok": False, "reason": "blurry"}, "model_version": "sha256:abc", "findings": []}


@pytest.fixture(autouse=True)
def empty_storage():
    yield
    for name in default_storage.listdir("")[1]:
        default_storage.delete(name)


class Reply:
    def __init__(self, body=None, status=200):
        self.body, self.status_code = body, status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(self.status_code)

    def json(self):
        return self.body


@pytest.fixture
def inference(monkeypatch):
    """Replaces the inference service; set .reply to a Reply or an exception."""
    class Fake:
        reply, calls = Reply(FINDINGS), 0

        def post(self, url, **kwargs):
            self.calls += 1
            if isinstance(self.reply, Exception):
                raise self.reply
            return self.reply
    fake = Fake()
    monkeypatch.setattr(tasks.requests, "post", fake.post)
    return fake


def signed_in(email="anna@example.com", consent=True):
    client = APIClient()
    data = {"email": email, "password": PASSWORD}
    assert client.post("/api/auth/register", data).status_code == 201
    token = client.post("/api/auth/login", data).data["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    if consent:
        assert client.post("/api/consent").data["accepted"]
    return client


def upload(client, data=JPEG, name="photo.jpg"):
    file = io.BytesIO(data)
    file.name = name
    return client.post("/api/analyses", {"photo": file}, format="multipart")


# --- FR-1, NFR-8

@pytest.mark.parametrize("method, path", [
    ("get", "/api/analyses"), ("post", "/api/analyses"), ("post", "/api/consent"),
    ("delete", "/api/account"),
    ("get", "/api/analyses/00000000-0000-0000-0000-000000000000"),
])
def test_401_without_a_token(method, path):
    assert getattr(APIClient(), method)(path).status_code == 401


def test_401_with_an_expired_token():
    signed_in()
    token = AccessToken.for_user(User.objects.get())
    token.set_exp(lifetime=-token.lifetime)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    assert client.get("/api/analyses").status_code == 401


def test_password_is_hashed_and_not_returned():
    body = {"email": "a@example.com", "password": PASSWORD}
    assert "password" not in APIClient().post("/api/auth/register", body).data
    user = User.objects.get()
    assert PASSWORD not in user.password and user.check_password(PASSWORD)


def test_email_is_unique_and_case_does_not_matter():
    signed_in("Anna@Example.com")
    client = APIClient()
    data = {"email": "ANNA@example.com", "password": PASSWORD}
    assert client.post("/api/auth/register", data).status_code == 400
    assert client.post("/api/auth/login", data).status_code == 200


def test_weak_password_is_refused():
    reply = APIClient().post("/api/auth/register", {"email": "a@example.com", "password": "12345678"})
    assert reply.status_code == 400 and "password" in reply.data


# --- FR-2

def test_403_before_consent(inference):
    client = signed_in(consent=False)
    assert upload(client).status_code == 403
    assert not Analysis.objects.exists()
    client.post("/api/consent")
    client.post("/api/consent")
    assert User.objects.get().consents.count() == 1
    assert upload(client).status_code == 202


# --- FR-3

@pytest.mark.parametrize("data", [
    b"GIF89a" + b"0" * 100, b"%PDF-1.7", b"\xff\xd8\xff" + b"0" * settings.MAX_PHOTO_BYTES,
])
def test_wrong_files_are_refused(inference, data):
    assert upload(signed_in(), data).status_code == 400
    assert not Analysis.objects.exists()


# --- FR-5, FR-6, FR-4

def test_findings_are_stored_and_returned(inference):
    client = signed_in()
    body = client.get(f"/api/analyses/{upload(client).data['id']}").data
    assert body["status"] == "done" and body["model_version"] == "sha256:abc"
    assert [f["confidence"] for f in body["findings"]] == [0.9, 0.4]
    assert body["findings"][0]["x"] == 5 and body["findings"][0]["height"] == 80


def test_unusable_photo_is_rejected_with_a_reason(inference):
    inference.reply = Reply(BLURRY)
    client = signed_in()
    body = client.get(f"/api/analyses/{upload(client).data['id']}").data
    assert (body["status"], body["quality_reason"], body["findings"]) == ("rejected", "blurry", [])


def test_damaged_photo_is_not_retried(inference):
    inference.reply = Reply(status=422)
    upload(signed_in())
    assert Analysis.objects.get().quality_reason == "damaged" and inference.calls == 1


# --- NFR-6

@pytest.mark.parametrize("reply", [requests.ConnectionError(), Reply(status=500)])
def test_failed_job_is_retried_twice_and_reported(inference, reply):
    inference.reply = reply
    client = signed_in()
    pk = upload(client).data["id"]
    assert inference.calls == 3
    assert client.get(f"/api/analyses/{pk}").data["status"] == "failed"


def test_nothing_is_left_when_the_queue_is_down(monkeypatch):
    def down(*args):
        raise OperationalError
    monkeypatch.setattr(tasks.analyse, "delay", down)
    assert upload(signed_in()).status_code == 503
    assert not Analysis.objects.exists() and default_storage.listdir("")[1] == []


def test_analysis_deleted_during_the_job_does_not_come_back(inference):
    upload(signed_in())
    pk = Analysis.objects.get().pk
    Analysis.objects.all().delete()
    tasks.finish(pk, "done", FINDINGS["findings"])
    tasks.analyse(str(pk))
    assert not Analysis.objects.exists()


# --- FR-9, FR-10, NFR-9

def test_other_users_analyses_are_invisible(inference):
    anna, boris = signed_in(), signed_in("boris@example.com")
    pk = upload(anna).data["id"]
    assert boris.get("/api/analyses").data["count"] == 0
    assert boris.get(f"/api/analyses/{pk}").status_code == 404
    assert boris.delete(f"/api/analyses/{pk}").status_code == 404
    history = anna.get("/api/analyses").data
    assert history["count"] == 1 and history["results"][0]["findings_count"] == 2


def test_history_is_newest_first(inference):
    client = signed_in()
    ids = [str(upload(client).data["id"]) for _ in range(3)]
    assert [a["id"] for a in client.get("/api/analyses").data["results"]] == ids[::-1]


def test_delete_removes_the_record_and_the_photo(inference):
    client = signed_in()
    pk = upload(client, name="Anna Ivanova.jpg").data["id"]
    assert default_storage.listdir("")[1] == [str(pk)]  # the file name is not kept
    assert client.delete(f"/api/analyses/{pk}").status_code == 204
    assert default_storage.listdir("")[1] == [] and not Analysis.objects.exists()


# --- FR-17

def test_account_is_deleted_with_all_its_data(inference):
    anna, boris = signed_in(), signed_in("boris@example.com")
    upload(anna)
    upload(anna)
    kept = str(upload(boris).data["id"])
    refresh = str(RefreshToken.for_user(User.objects.get(email="anna@example.com")))

    assert anna.delete("/api/account", {"password": PASSWORD}).status_code == 204
    assert [user.email for user in User.objects.all()] == ["boris@example.com"]
    assert Consent.objects.count() == 1 and Finding.objects.count() == 2
    assert [str(a.pk) for a in Analysis.objects.all()] == default_storage.listdir("")[1] == [kept]

    data = {"email": "anna@example.com", "password": PASSWORD}
    assert APIClient().post("/api/auth/login", data).status_code == 401
    assert APIClient().post("/api/auth/refresh", {"refresh": refresh}).status_code == 401
    assert anna.get("/api/analyses").status_code == 401


@pytest.mark.parametrize("data", [{}, {"password": "wrong"}])
def test_account_is_not_deleted_without_the_password(inference, data):
    client = signed_in()
    upload(client)
    assert client.delete("/api/account", data).status_code == 400
    assert User.objects.exists() and len(default_storage.listdir("")[1]) == 1


def test_account_stays_when_the_storage_fails(inference, monkeypatch):
    client = signed_in()
    upload(client)
    client.raise_request_exception = False
    with monkeypatch.context() as broken:
        def down(*args):
            raise OSError
        broken.setattr(type(storages["default"]), "delete", down)
        assert client.delete("/api/account", {"password": PASSWORD}).status_code == 500
    assert Analysis.objects.count() == 1
    assert client.delete("/api/account", {"password": PASSWORD}).status_code == 204


def test_no_photo_is_left_when_the_account_is_deleted_during_an_upload(monkeypatch):
    def save(analysis):
        Analysis.photo.field.pre_save(analysis, True)  # the photo is stored before the record
        raise IntegrityError
    client = signed_in()
    monkeypatch.setattr(Analysis, "save", save)
    assert upload(client).status_code == 401
    assert default_storage.listdir("")[1] == []


def test_photo_link_is_signed_and_expires():
    options = settings.S3_PUBLIC["OPTIONS"] | {"access_key": "key", "secret_key": "secret"}
    url = S3Storage(**options).url("photo")
    assert url.startswith("http://localhost:9000/photos/photo?")
    assert "X-Amz-Signature=" in url and "X-Amz-Expires=900" in url


def test_admin_is_only_for_staff_and_has_its_styles(client, inference):
    upload(signed_in())
    client.force_login(User.objects.get())
    assert client.get("/admin/analyses/analysis/").status_code == 302

    client.force_login(User.objects.create_superuser("admin@example.com", PASSWORD))
    page = client.get("/admin/analyses/analysis/")
    assert page.status_code == 200
    assert b'<span class="badge done">' in page.content
    assert b"admin_theme.css" in page.content
    assert b"/photos/" not in page.content
    analysis = client.get(f"/admin/analyses/analysis/{Analysis.objects.get().pk}/change/")
    assert analysis.status_code == 200 and b"/photos/" not in analysis.content
    assert client.get("/admin/accounts/user/").status_code == 200
    assert client.get("/admin/accounts/user/add/").status_code == 403


def test_static_files_are_found():
    assert finders.find("admin_theme.css") and finders.find("admin/css/base.css")
