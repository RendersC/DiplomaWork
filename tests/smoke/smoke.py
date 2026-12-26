"""Main scenario against the running Docker Compose deployment (SC1 without the UI).

    python tests/smoke/smoke.py prototype/assets/sample-teeth.jpg
"""
import secrets
import sys
import time
import uuid

import requests

API = "http://localhost:8000/api"


def main(photo):
    session = requests.Session()
    # Not a second uuid: two hex strings often look alike, and the backend refuses a password
    # that is similar to the e-mail.
    account = {"email": f"smoke-{uuid.uuid4().hex}@example.com",
               "password": secrets.token_urlsafe(24)}
    for _ in range(60):
        try:
            session.get(f"{API}/analyses", timeout=5)
            break
        except requests.ConnectionError:
            time.sleep(1)
    session.post(f"{API}/auth/register", json=account).raise_for_status()
    token = session.post(f"{API}/auth/login", json=account).json()["access"]
    session.headers["Authorization"] = f"Bearer {token}"

    def upload():
        with open(photo, "rb") as file:
            return session.post(f"{API}/analyses", files={"photo": file})

    assert upload().status_code == 403, "upload must be refused before consent"
    session.post(f"{API}/consent").raise_for_status()

    started = time.perf_counter()
    reply = upload()
    assert reply.status_code == 202, reply.text
    url = f"{API}/analyses/{reply.json()['id']}"
    while (analysis := session.get(url).json())["status"] in ("queued", "processing"):
        assert time.perf_counter() - started < 60, "the analysis takes too long"
        time.sleep(0.2)
    print(f"{analysis['status']} in {time.perf_counter() - started:.1f} s:", analysis["findings"])
    assert analysis["status"] == "done", analysis

    link = analysis["photo_url"]
    with open(photo, "rb") as file:
        assert requests.get(link).content == file.read(), "the signed link must open the photo"
    assert requests.get(link.split("?")[0]).status_code == 403, "an unsigned link must not"

    assert session.delete(url).status_code == 204
    assert session.get(url).status_code == 404
    assert requests.get(link).status_code == 404, "the photo must be deleted"
    print("Smoke test passed")


if __name__ == "__main__":
    main(sys.argv[1])
