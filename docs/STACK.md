# Technology stack

The project uses a Python/Django backend, server-rendered responsive pages, a React budget preview and a reproducible local preference model.

| Component | Implementation |
| --- | --- |
| Language | Python 3.12–3.14 |
| Web framework | Django 5.2 LTS |
| API | Django REST Framework, session authentication, JSON read endpoints |
| Local database | SQLite with migrations and transaction/constraint tests |
| Production database | MySQL through mysqlclient, strict SQL mode |
| Frontend | Django HTML templates, CSS, JavaScript, React 19, TypeScript, Vite |
| Design | Original mark, local Manrope and Newsreader fonts, responsive editorial components |
| ML | Synthetic logistic preference ranking, JSON model artifact and deterministic holdout |
| Optimization | Bounded route permutations, activity and budget constraints |
| Email | Resend REST API; private file-based development mailbox |
| CAPTCHA | Google reCAPTCHA v2/v3; local session-bound arithmetic challenge in debug |
| Document export | ReportLab PDF and iCalendar |
| Static delivery | WhiteNoise, compressed manifest assets and content-addressed filenames |
| Application hosting | Gunicorn and MySQL in production configuration |
| Quality | Django tests, coverage.py, TypeScript build, local browser/concurrency verification, GitHub Actions |

## Application modules

| Path | Purpose |
| --- | --- |
| `trailhatch/` | Django configuration, URL routing, WSGI entry point |
| `journeys/models.py` | Trip, collaborator, favorite, revision, rate-window and email identity records |
| `journeys/views.py` | Authenticated and public request handlers, API and SEO responses |
| `journeys/planning.py` | Itinerary constraints, optimization and cost estimates |
| `journeys/recommendations.py` | Training, inference and holdout evaluation |
| `journeys/catalog*.py` | Curated destination and activity data |
| `journeys/verification.py` | Random one-time code generation and transactional verification |
| `journeys/captcha.py`, `email_service.py` | Provider and local development adapters |
| `frontend/src/` | React live budget preview |
| `templates/`, `static/trailhatch/` | Server-rendered screens, site interaction, media and styles |
| `scripts/` | Wiki publishing, licensed photo import and local load test |
| `.github/workflows/` | Build, SQLite checks, MySQL integration and repository security checks |

Version pins and install requirements live in requirements.txt, requirements-dev.txt, requirements-production.txt and frontend/package-lock.json. The academic roadmap also identifies Scikit-learn, OR-Tools, Pandas and live travel provider integration as research and assessment targets.
