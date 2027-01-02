# 14. Security Checklist

State on 02.01.2027 (DIP-32). Covers NFR-8, NFR-9 and NFR-10. Repeat before each submission and after the deployment
on the server (DIP-40). This is a self-check of the team, not a penetration test.

| # | Check | How it is checked | Result |
|---|---|---|---|
| 1 | HTTP is redirected to HTTPS; TLS 1.2 or newer | `curl`: 301 to `https://`; a TLS 1.1 connection is refused | Pass, self-signed certificate |
| 2 | Only Nginx is open to the network | Ports in `docker-compose.yml`; the API port does not answer on the network address of the computer | Pass |
| 3 | Security headers on the application, API and admin pages | `tests/smoke/smoke.py` in CI | Pass |
| 4 | Content Security Policy does not break the pages | Main scenario and admin pages in Chrome | Pass |
| 5 | Django production settings | `check --deploy --fail-level WARNING` in CI. W004 and W008 are silenced: Nginx does the redirect and HSTS | Pass |
| 6 | Passwords are hashed, weak ones are refused | API tests | Pass |
| 7 | Tokens expire: access 15 min, refresh 1 day | API test, settings | Pass |
| 8 | Password guessing is limited | 40 log-in attempts in a row: 23 answered, 17 refused with 429 | Pass |
| 9 | A user sees only own analyses | API test: 404 for the analyses of others | Pass |
| 10 | Photos open only by a signed link for 15 min; the bucket cannot be listed or written to | Smoke test; `curl`: 403 | Pass |
| 11 | Uploads: at most 10 MB, JPEG or PNG by content | API tests; a 12 MB request gets 413 from Nginx | Pass |
| 12 | The account is deleted with all data | API tests | Pass |
| 13 | No secrets in the Git history | gitleaks in CI for all commits; a planted test token is found | Pass |
| 14 | No known vulnerabilities in dependencies | `pip-audit` (backend, inference), `npm audit --omit=dev` on 02.01.2027 | Pass |
| 15 | Containers of our services do not run as root | `USER` in the Dockerfiles | Backend, worker, inference: pass. Nginx: the main process is root, the workers are not |
| 16 | Logs contain no addresses of users and no photo links | Access log of Nginx is off | Pass |

## Known limits

- **Refresh tokens cannot be revoked.** After "Exit" a stolen token works until it expires (at most 1 day).
- **Tokens are in `sessionStorage`,** so a script injected into the page could read them. The Content Security Policy
  allows only our own scripts, which lowers this risk.
- **The log-in limit counts attempts per address,** not per account.
- Traffic between containers is not encrypted; they run on one server.

## Before the server is opened to users (DIP-40)

1. New random values for every secret in `.env`; `DJANGO_SECRET_KEY` of at least 50 characters.
2. A real certificate (`CERTS`), then `HSTS_SECONDS=31536000`.
3. `DJANGO_ALLOWED_HOSTS` and `S3_PUBLIC_ENDPOINT` with the domain.
4. A firewall: only ports 80, 443 and SSH.
5. This checklist again, on the server.
