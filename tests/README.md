# Tests

Mapping between the requirements ([docs/06-requirements.md](../docs/06-requirements.md)) and the tests that verify them
([docs/09-verification-plan.md](../docs/09-verification-plan.md)). State on 24.12.2026.

- **Backend:** `src/backend/tests/test_api.py`; **inference:** `src/inference/tests/`; **data and training:** `ml/tests/`.
- **Smoke:** `tests/smoke/smoke.py`, the main scenario on the full Docker Compose deployment. In CI it runs with a stub model
  that always returns one box, so it checks the platform, not the detection quality.

| Requirement | Test | Type | Status |
|---|---|---|---|
| FR-1 | `test_401_without_a_token`, `test_401_with_an_expired_token`, `test_email_is_unique_and_case_does_not_matter`; smoke | API | passes |
| FR-2 | `test_403_before_consent`; smoke. Content of the consent text | API; E2E | passes; content checked by hand, E2E planned (DIP-26) |
| FR-3 | `test_wrong_files_are_refused` | API | passes |
| FR-4 | `test_unusable_photo_is_rejected_without_detection`, `test_unusable_photo_is_rejected_with_a_reason`. Rate on 50 unusable / 50 good photos | Inference, API; experiment | passes; rate planned (DIP-33) |
| FR-5 | `test_box_is_returned_in_photo_pixels`, `test_findings_are_stored_and_returned`; smoke | Inference, API | passes with a stub model (CI) and with the trained model (laptop) |
| FR-6 | Boxes drawn at returned coordinates, summary text | E2E (Playwright) | planned (DIP-26) |
| FR-8 (Should) | Explanation never reports caries when there are 0 findings | Unit | after the MVP |
| FR-9 | `test_other_users_analyses_are_invisible`, `test_history_is_newest_first`. Screen | API; E2E | passes; E2E planned (DIP-26) |
| FR-10 | `test_delete_removes_the_record_and_the_photo`; smoke. Screen | API; E2E | passes; E2E planned (DIP-26) |
| FR-17 | `test_account_is_deleted_with_all_its_data`, `test_account_is_not_deleted_without_the_password`, `test_account_stays_when_the_storage_fails`, `test_no_photo_is_left_when_the_account_is_deleted_during_an_upload` | API | passes |
| NFR-1, NFR-2, NFR-3, NFR-4 | Latency and throughput under load | Load (Locust) | planned (DIP-36) |
| NFR-5 (Should) | Result returned when the LLM is down | Fault injection | after the MVP |
| NFR-6 (Should) | `test_failed_job_is_retried_twice_and_reported`, `test_nothing_is_left_when_the_queue_is_down` | API | passes |
| NFR-7 | mAP@0.5 and recall on the frozen test split; `test_manifest_has_no_patient_leakage` | Experiment; unit | split passes; experiment planned (DIP-35) |
| NFR-8 | `test_password_is_hashed_and_not_returned`, `test_401_with_an_expired_token`. HTTPS and headers: smoke; `check --deploy`; [checklist](../docs/14-security-checklist.md) | API; CI; checklist | passes |
| NFR-9 | `test_photo_link_is_signed_and_expires`; smoke: unsigned link returns 403 | API | passes |
| NFR-10 | No secrets in the repository | gitleaks (CI) | passes |
| NFR-11 | Key scenarios at 390 px | E2E (Playwright) | planned (DIP-26) |
| NFR-13 | CI on every pull request; the backend job fails below 70% coverage | CI | passes |
| NFR-14 | Smoke test starts `docker compose up` in CI. Clean machine with the README only | CI; manual | passes in CI; manual planned (DIP-40) |
| NFR-15 | Disclaimer on the result page | E2E | planned (DIP-26) |
| NFR-16 | AI notice and measured quality on the screens | E2E | checked by hand; E2E planned (DIP-26), test split numbers after DIP-35 |
