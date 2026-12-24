# ADR 0002. Analyse photos in a background job; the browser polls the status

Status: accepted, 22.12.2026 (DIP-17). Comparison with scores: [05](../05-technology-comparison.md) §5.4.

**Context.** An analysis uses the CPU for a noticeable time and depends on another service that
can fail. The history must open fast during analyses (NFR-4), and a failed job must be retried
and reported (NFR-6).

**Decision.** `POST /api/analyses` stores the photo, adds a Celery job to Redis and answers
202. The worker calls `/detect` with a 30 s timeout and at most two retries. The browser asks for
the status every second. States: [07](../07-architecture.md) §7.7.

**Alternatives**

| Alternative | Why not |
|---|---|
| Synchronous request | Less code, but slow analyses occupy the web workers (against NFR-4), and closing the page loses the result. |
| WebSocket or server-sent events instead of polling | The result appears sooner, but needs an asynchronous server and handling of lost connections. With a target of 5 s (NFR-2) a delay of up to 1 s is acceptable. |
| RabbitMQ or Kafka | Stronger delivery guarantees, but one more system for a team of two. |

**Consequences**
- (+) Web workers stay free; temporary failures are hidden from the user.
- (−) A job may run twice, so saving the result replaces the old findings in one transaction.
- (−) The user may delete an analysis while it runs; the worker then discards the result.
- (−) If Redis is down, uploads are refused with 503, and no record or photo is left.

All of these cases have tests in `src/backend/tests/test_api.py`, except the real restart of
Redis or the worker.
