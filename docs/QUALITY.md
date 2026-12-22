# Quality and verification

## Current development evidence

| Check | Result |
| --- | --- |
| Django automated suite | 27 tests passed |
| Chromium desktop and 390px mobile | Registration, username check, password controls, email verification, dropdowns, travel story, contact, planner and trip generation passed |
| Concurrent local users | 5/5 and 10/10 complete journeys in 17.19 seconds; competing edits rejected with HTTP 409 |
| Catalogue/media | All 46 destination pages and images verified |
| Production static build | TypeScript and Vite build completed |
| Provider configuration | Mocked Resend and reCAPTCHA v2/v3 responses tested; local email/CAPTCHA workflow verified |
| Migration and system checks | Passed; missing live provider credentials reported by deployment checks |
| Measured Python coverage | 985/1,077 lines (91.5%); 231/302 branches (76.5%); 88% combined |
| Synthetic recommendation model | 400 holdout examples, 78.75% accuracy, 54% majority baseline, 0.487 log loss |

Live Google widget rendering and actual Resend email delivery await configured provider keys. The local development workflow was exercised independently. The recommendation metrics measure synthetic preference behavior, not real traveler satisfaction.

## Reproduce locally

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe manage.py test journeys
.\.venv\Scripts\python.exe -m coverage run --branch --source=journeys,trailhatch --omit='*/migrations/*,*/tests.py' manage.py test journeys
.\.venv\Scripts\python.exe -m coverage report --show-missing
.\.venv\Scripts\python.exe manage.py evaluate_model
```

The measured coverage report also included model training/evaluation, SEO export and WSGI initialization. Use the isolated loopback load harness with DJANGO_SQLITE_PATH and TRAILHATCH_TEST_ORIGIN configured:

```powershell
.\.venv\Scripts\python.exe scripts/smoke_load.py --groups 5 10
```

## CI coverage

The application workflow runs a SQLite test and coverage job, TypeScript/Vite build, migration drift check, static collection and deterministic model evaluation. The MySQL 8.4 service job also completed migrations and all 27 Django tests successfully. [Application CI results](https://github.com/ahmershahdev/trailhatch/actions/runs/51139854914).

The repository workflow scans Git history using a pinned, digest-verified Gitleaks archive. Three exact historical fingerprints document five verified synthetic-password matches in isolated authentication tests. Scanning remains active for other matches.

## Academic release gates

The planned 2028 academic/public release includes further requirements-to-test traceability, 100% measurable first-party branch coverage, MySQL load and production validation, live-provider validation, broader browser/accessibility checks, recovery and backup exercises, campus assessment and owner publication approval. These targets are tracked by the [semester roadmap](https://github.com/ahmershahdev/trailhatch/blob/main/docs/ROADMAP.md).
