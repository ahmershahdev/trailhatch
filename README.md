<p align="center">
  <img src="static/trailhatch/mark.svg" alt="Trailhatch mountain and trail logo" width="104" height="104">
</p>

<h1 align="center">Trailhatch</h1>

<p align="center"><strong>Discover somewhere new. Build a journey that feels like you.</strong></p>

<p align="center">Personalized travel planning · Route-aware itineraries · Budget optimization · Collaboration</p>

<p align="center">
  <a href="https://github.com/ahmershahdev/trailhatch/wiki">Project wiki</a> ·
  <a href="https://github.com/ahmershahdev/trailhatch/releases">Releases</a> ·
  <a href="#run-locally">Run locally</a> ·
  <a href="#interface-preview">Interface preview</a>
</p>

---

Trailhatch is an AI-assisted travel planner built with Django and React/TypeScript. A curated global destination catalogue, a reproducible preference-ranking model and a constrained route optimizer help travelers create flexible daily itineraries with transparent budget estimates.

**Current release** — v0.2.0, private development prerelease. The repository is part of the Aptech DISM / ACCP Semester 6 (ADSE-II) academic project.

| Catalogue | Planning | Verification |
| --- | --- | --- |
| 46 destinations across 6 regions | 242 curated activities | 27 automated Django tests passed |
| Personalized preference ranking | Trips from 1 to 14 days | 5- and 10-client concurrent runs passed |

## Interface preview

<p>Four screenshots from the implemented application, captured during desktop and mobile browser verification using synthetic travel data.</p>

<table>
  <tr>
    <td align="center" width="50%"><strong>Destination journal</strong><br><img src="docs/screenshots/home-desktop.webp" width="480" alt="Cinematic Trailhatch landing page with curated destinations"></td>
    <td align="center" width="50%"><strong>Explore and filter</strong><br><img src="docs/screenshots/explore-dropdown.webp" width="480" alt="Searchable destination catalogue with themed region dropdown"></td>
  </tr>
  <tr>
    <td align="center" width="50%"><strong>Scenic route storytelling</strong><br><img src="docs/screenshots/rail-desktop.webp" width="480" alt="Animated miniature train, alpine landscape and horizontal travel story"></td>
    <td align="center" width="50%"><strong>Itinerary workspace</strong><br><img src="docs/screenshots/trip-desktop.webp" width="480" alt="Generated itinerary displaying day schedule, budget and editing controls"></td>
  </tr>
</table>

Explore the additional [design gallery](docs/DESIGN.md) for mobile, registration and planner screens.

## Portfolio and walkthrough

These portfolio resources are prepared locally and will become available when the portfolio is published.

| Resource | What it covers |
| --- | --- |
| [Trailhatch project page](https://ahmershah.dev/projects/trailhatch) | The destination journal, screenshots, route planning, architecture and verification |
| [Narrated walkthrough](https://ahmershah.dev/projects/trailhatch/walkthrough-720.mp4) | An annotated tour of the actual local application screens. [English captions](https://ahmershah.dev/projects/trailhatch/walkthrough.vtt) |
| [A Trip Is a Versioned Decision in Trailhatch](https://ahmershah.dev/blogs/trailhatch-a-trip-is-a-versioned-decision) · 7 min | Preference ranking, bounded routes, safe retries, verification and stale edits |
| [Trailhatch case study](https://ahmershah.dev/blogs/trailhatch-case-study-building-a-travel-planner) · 8 min | Design decisions, implementation, measured verification, lessons and outstanding release checks |

## Features

| Module | Implemented functionality |
| --- | --- |
| **Discover** | 46 destination guides, search, region filtering, pagination, curated photography, suggested seasons and activity estimates |
| **Plan** | Date, traveler, budget, pace, interests and mobility preferences, live budget preview and route-aware itinerary proposals |
| **Personalize** | Deterministic synthetic logistic preference ranking and bounded route optimization |
| **Manage trips** | Edit or regenerate activities, add notes, view estimates and restore revisions |
| **Collaborate** | Favorites, viewer/editor roles, revocable public share links and PDF/iCalendar exports |
| **Accounts** | Verified email registration, one-time six-digit codes, live username availability, password strength and visibility controls |
| **Support** | Contact, About, privacy, terms, refund policy and photography credits |
| **Design** | Responsive editorial typography, searchable accessible dropdowns, three-by-three footer, horizontal stories and an animated 3D train illustration |

The catalogue uses illustrative costs, temperatures and transfer-time estimates. Confirm current prices, opening hours, accessibility and travel conditions with the relevant providers.

## Technology stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Django 5.2, Django REST Framework |
| Frontend | Django templates, React, TypeScript, Vite, CSS, JavaScript |
| Database | SQLite (local), MySQL (production configuration and CI integration) |
| Recommendations | Reproducible synthetic logistic preference model |
| Optimization | Bounded route permutation search and planning constraints |
| Authentication | Django sessions, verified email, protected one-time codes |
| Email and anti-abuse | Resend REST integration, configurable Google reCAPTCHA v2/v3, local development adapters |
| Exports and delivery | ReportLab PDF, iCalendar, WhiteNoise compressed static assets |
| Quality | Django tests, coverage.py, Node/TypeScript build, GitHub Actions, local concurrent smoke harness |

## Architecture

```mermaid
flowchart LR
    B["Traveler / collaborator / staff"] --> UI["Django templates + JS<br/>React budget preview"]
    UI --> M["Security middleware<br/>CSRF · nonce CSP · rate limits"]
    M --> V["Django views and DRF"]
    V --> A["Accounts and email verification"]
    V --> T["Trip services and permissions"]
    V --> P["Public catalogue and SEO"]
    A --> E["Resend / local mailbox"]
    A --> C["Google reCAPTCHA / local challenge"]
    T --> R["Preference ranking + route optimizer"]
    R --> D["Curated destination catalogue<br/>Versioned model artifact"]
    T --> X["PDF / iCalendar"]
    A --> ORM["Django ORM"]
    T --> ORM
    ORM --> DB[("SQLite / MySQL")]
    UI -.-> S["Hashed static assets<br/>WhiteNoise"]
```

## Entity relationship diagram

```mermaid
erDiagram
    USER ||--o| EMAIL_IDENTITY : verifies
    USER ||--o{ TRIP : owns
    USER ||--o{ COLLABORATOR : joins
    TRIP ||--o{ COLLABORATOR : grants
    TRIP ||--o{ REVISION : versions
    USER ||--o{ FAVORITE : saves

    USER {
        bigint id PK
        string username UK
        string email
        string password_hash
        boolean is_active
    }
    EMAIL_IDENTITY {
        bigint id PK
        bigint user_id FK
        string email UK
        datetime verified_at
        uuid generation
        string code_digest
        datetime expires_at
        datetime last_sent_at
        int attempts
    }
    TRIP {
        uuid id PK
        bigint owner_id FK
        string destination
        date start
        date end
        int travelers
        int budget
        json itinerary
        int version
        uuid share_token UK
    }
    COLLABORATOR {
        bigint id PK
        uuid trip_id FK
        bigint user_id FK
        boolean can_edit
    }
    REVISION {
        bigint id PK
        uuid trip_id FK
        int version
        json itinerary
        json details
    }
    FAVORITE {
        bigint id PK
        bigint user_id FK
        string destination
    }
    RATE_WINDOW {
        string key PK
        int count
        datetime expires
    }
```

Trip schedules are structured JSON snapshots. Revisions are transactional and uniquely versioned. The destination slug references the curated catalogue in application source. See [architecture and data model](docs/ARCHITECTURE.md).

## Security and privacy

- Django session authentication, password hashing and server-side validation.
- Random six-digit email codes stored as secret-keyed digests, ten-minute expiry, one-time activation, resend cooldown and attempt limits.
- CSRF protection, fresh per-response CSP nonces, restrictive framing rules, secure cookie and HTTPS settings for production.
- Honeypot and configurable reCAPTCHA v2/v3 verification, with hostname, action and v3 score checks.
- Role-scoped trip access, ORM parameterization, database constraints and atomic version-conditional writes to prevent stale edits.
- Database-backed rate limiting, creation idempotency and revocable public share tokens.
- Environment-managed provider credentials and compressed content-hashed static files.

See the [security engineering guide](docs/SECURITY-ENGINEERING.md) for controls, trust boundaries, dependency findings and production prerequisites.

## SEO and discoverability

The configured canonical domain is [trailhatch.ahmershah.dev](https://trailhatch.ahmershah.dev). Public pages render semantic HTML, title and description metadata, canonical URLs, Open Graph/Twitter metadata, JSON-LD and breadcrumb markup. Runtime-generated `sitemap.xml` includes 54 public URLs. Robots directives and noindex headers protect private account, trip and API routes from indexing. The `llms.txt` and `llms-full.txt` files describe public catalogue content.

The canonical domain is the intended deployment address. Production hosting and verification remain pending.

Read [SEO and indexing](docs/SEO.md).

## Run locally

Requires Python 3.12–3.14 and a supported Node.js LTS version 22 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Set-Location frontend
npm ci
npm run build
Set-Location ..
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Create a traveler account, complete the local security challenge and open the latest private email message in `.local/mail/` for the six-digit verification code. Explore a destination and generate a trip.

The default development setup uses SQLite and local email/CAPTCHA adapters. For production, configure MySQL, HTTPS, Resend and Google reCAPTCHA using [environment settings](.env.example). The [setup and deployment guide](docs/IMPLEMENTATION.md) describes the required settings and checks.

## Verification

| Check | Measured result |
| --- | --- |
| Django automated tests | 27 passed |
| MySQL 8.4 integration | Migrations and all 27 Django tests passed in GitHub Actions |
| Chromium desktop/mobile journey | Passed |
| Concurrent local journeys | 5/5 and 10/10, including competing writes; 17.19 seconds total |
| Python coverage | 985/1,077 lines (91.5%), 231/302 branches (76.5%), 88% combined |
| Synthetic model holdout | 78.75% accuracy vs. 54% majority baseline, 400 examples |
| TypeScript and Vite production build | Passed |
| Provider adapters | Resend and reCAPTCHA v2/v3 mocked responses passed; local delivery demonstrated |

```powershell
.\.venv\Scripts\python.exe manage.py test journeys
.\.venv\Scripts\python.exe manage.py evaluate_model
.\.venv\Scripts\python.exe manage.py collectstatic --noinput
```

[Verification details and unresolved assessment items](docs/QUALITY.md) · [Application CI](https://github.com/ahmershahdev/trailhatch/actions/workflows/application-checks.yml)

## Academic roadmap and publication

Trailhatch is developed independently for Aptech DISM / ACCP, Semester 6 (ADSE-II). The planned semester completion and public repository date is **1 August 2028**, following faculty assessment and owner approval. The graduation target is August 2028.

Current development evidence covers local implementations and mocked provider integrations. Live credentials, production deployment, faculty review and the academic 100% branch-coverage target remain pending.

- [Semester roadmap](docs/ROADMAP.md) and [GitHub milestones](https://github.com/ahmershahdev/trailhatch/milestones)
- [Academic submission plan](docs/SUBMISSION.md)
- [GitHub wiki](https://github.com/ahmershahdev/trailhatch/wiki)
- [Changelog](CHANGELOG.md)
- [Implementation details](docs/IMPLEMENTATION.md)


## Source mirrors

The canonical development source is [GitHub](https://github.com/ahmershahdev/trailhatch). Private Git mirrors preserve the same main branch and annotated release tag on [GitLab](https://gitlab.com/ahmershahdev/trailhatch), [Codeberg](https://codeberg.org/ahmershahdev/trailhatch) and [Bitbucket](https://bitbucket.org/ahmershahdev/trailhatch). GitHub, GitLab and Codeberg are designated for archival after verification. Bitbucket retains the matching source snapshot.

See the [archive disposition](docs/ROADMAP.md#development-archive-disposition) for completed preview tasks and deferred academic requirements.

## License and credits

Code is licensed under [Apache-2.0](LICENSE). Destination photography retains its individual source and license attribution in [photo credits](journeys/photo_credits.json) and the application credits page. The original Trailhatch artwork and font license files are included in the repository.

[Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Security policy](SECURITY.md)
