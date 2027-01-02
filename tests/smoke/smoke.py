"""Main scenario against the running Docker Compose deployment (SC1 without the UI).

    python tests/smoke/smoke.py prototype/assets/sample-teeth.jpg [https://localhost:8443]
"""
import secrets
import sys
import time
import uuid

import requests
import urllib3

urllib3.disable_warnings()  # the certificate of a local deployment is self-signed


def main(photo, site="https://localhost"):
    api = f"{site}/api"
    session = requests.Session()
    session.verify = False
    # Not a second uuid: two hex strings often look alike, and the backend refuses a password
    # that is similar to the e-mail.
    account = {"email": f"smoke-{uuid.uuid4().hex}@example.com",
               "password": secrets.token_urlsafe(24)}
    for _ in range(60):
        try:
            if session.get(f"{api}/analyses", timeout=5).status_code == 401:
                break
        except requests.ConnectionError:
            pass
        time.sleep(1)

    page = session.get(f"{site}/history")
    assert page.ok and '<div id="root">' in page.text, "every address must open the application"
    for header in ("Strict-Transport-Security", "Content-Security-Policy", "X-Frame-Options",
                   "X-Content-Type-Options", "Referrer-Policy"):
        for path in ("/", "/api/consent", "/admin/login/"):
            value = session.get(site + path).headers.get(header)
            assert value and (header == "Content-Security-Policy" or "," not in value), (path, header)
    session.post(f"{api}/auth/register", json=account).raise_for_status()
    token = session.post(f"{api}/auth/login", json=account).json()["access"]
    session.headers["Authorization"] = f"Bearer {token}"

    def upload():
        with open(photo, "rb") as file:
            return session.post(f"{api}/analyses", files={"photo": file})

    assert upload().status_code == 403, "upload must be refused before consent"
    session.post(f"{api}/consent").raise_for_status()

    started = time.perf_counter()
    reply = upload()
    assert reply.status_code == 202, reply.text
    url = f"{api}/analyses/{reply.json()['id']}"
    while (analysis := session.get(url).json())["status"] in ("queued", "processing"):
        assert time.perf_counter() - started < 60, "the analysis takes too long"
        time.sleep(0.2)
    print(f"{analysis['status']} in {time.perf_counter() - started:.1f} s:", analysis["findings"])
    assert analysis["status"] == "done", analysis

    link = analysis["photo_url"]
    assert link.startswith(f"{site}/"), "photos must be opened through nginx"
    anonymous = {"Authorization": None}
    with open(photo, "rb") as file:
        assert session.get(link, headers=anonymous).content == file.read(), "the signed link must open the photo"
    assert session.get(link.split("?")[0], headers=anonymous).status_code == 403, "an unsigned link must not"

    assert session.delete(url).status_code == 204
    assert session.get(url).status_code == 404
    assert session.get(link, headers=anonymous).status_code == 404, "the photo must be deleted"
    print("Smoke test passed")


if __name__ == "__main__":
    main(*sys.argv[1:])
