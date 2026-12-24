# ADR 0003. Private S3 storage; SeaweedFS instead of MinIO

Status: accepted, 22.12.2026 (DIP-17). Replaces the choice of MinIO in [05](../05-technology-comparison.md) §5.5.

**Context.** Photos of teeth are personal data. They must be private, opened only by links valid
for at most 15 minutes (NFR-9), removed on request (FR-10) and stored in Kazakhstan
([13](../13-standards-check.md) §13.3). MinIO was planned, but its repository is archived and its image is
no longer available on Docker Hub: the first CI deployment failed for this reason.

**Decision.** Keep the S3 protocol and signed links; run SeaweedFS 4.59 (Apache-2.0) as the storage.

**Alternatives**

| Alternative | Why not |
|---|---|
| An old MinIO image from another registry | No security updates for a service that stores personal data. |
| Cloud storage (AWS S3 and similar) | No maintenance, but photos would leave the country; also a paid external dependency. |
| Files on disk, served by the backend | No extra container, but photo traffic goes through the web workers, and links with expiry would be our own security code. |
| Photos in PostgreSQL | One system to back up, but the database grows quickly and signed links are impossible. |

**Consequences**
- (+) Only the container and variable names changed; the application code uses the S3 protocol, so
  the storage can be replaced again.
- (−) SeaweedFS is less familiar to the team; only basic S3 functions are used.
- (−) The storage port must be reachable by the browser; behind HTTPS it needs its own address (DIP-32).

The smoke test in CI checks that a signed link opens the photo, an unsigned link returns 403,
and a deleted photo returns 404.
