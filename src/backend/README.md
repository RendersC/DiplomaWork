# Backend

Django REST API and Celery worker: accounts, consent, analyses, history, deletion.

```
pip install -r requirements-dev.txt
python -m pytest          # needs no database, queue or storage
```

The whole platform is started from the repository root, see the main [README](../../README.md).

| Method | Path | Result |
|---|---|---|
| POST | `/api/auth/register`, `/login`, `/refresh` | JSON `email`, `password`; login returns `access` (15 min) and `refresh` (1 day) |
| DELETE | `/api/account` | JSON `password`; 204, removes the account, consents, analyses and photos; 400 for a wrong password |
| GET, POST | `/api/consent` | `{"version", "accepted"}`; POST accepts the current version |
| POST | `/api/analyses` | multipart field `photo`; 202 with `id`; 403 before consent; 400 for a wrong file |
| GET | `/api/analyses` | own history, newest first, 20 per page: `count`, `results` and `next`, the link to the next page (`null` on the last one) |
| GET | `/api/analyses/{id}` | `status`, `quality_reason`, `findings`, `photo_url` (signed, 15 min) |
| DELETE | `/api/analyses/{id}` | 204, removes the record and the photo |

`status`: `queued` → `processing` → `done`, `rejected` (`quality_reason`: `blurry`,
`low_resolution`, `damaged`) or `failed`. A finding is `x, y, width, height` in pixels of the
photo after EXIF rotation, `label` and `confidence`.
