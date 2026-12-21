# Trailhatch — Aptech DISM 6th Semester (ADSE-II)

**AI-powered travel planning and optimization**

Academic track: Aptech DISM / ACCP (Semester 6, ADSE-II).

| Planning item | Date or status |
|---|---|
| Planned semester completion / public repository date | **2028-08-01** (Pakistan time) |
| Visibility | Private during development and assessment |
| Publication | Planned on the stated date after actual semester completion, final verification and owner approval |
| Graduation target | August 2028 |

Six-month academic cycle ends 25 July 2028. A one-week completion/publication buffer aligns with the confirmed August 2028 graduation month. Exact August completion day is provisional.

> Status: academic project foundation. Implementation, measured tests and faculty assessment are pending.

## Project scope

Personalized itinerary generation, route and schedule optimization, budget planning, weather/places integration, sharing and travel-report export.

- **Traveler profiles, place and trip data** — Verified account roles, travel preferences, trip setup (dates, budget, group, accessibility), destinations and place catalogue with provenance. Travel dataset and provider adapters, weather/places fixtures, map constraints, data ingestion, validation, cache and privacy.
- **Itinerary and optimization engine** — Structured requirements and day/activity model, schedule and route optimization using constraints, travel times, opening windows and budget tracking. Editable itinerary builder, alternative routes and budgets, conflict warnings, itinerary scoring with explanation and deterministic local fixtures.
- **Custom ML and recommendations** — Train/evaluate content or preference ranking and cost/interest models using licensed or synthetic datasets, holdout and baseline metrics. Personalized suggestions, model inference and feedback, constrained plan proposals, clear live/cache/demo provenance and safe model failures.
- **Collaboration, exports and website** — Trip sharing and collaborator permissions, revocable public link, itinerary edits and revision history, PDF/ICS exports, notification and favorites. Trip dashboard, maps and accessible responsive UI, destination browsing, budget visuals, admin data controls and reports.
- **Python/Django and MySQL engineering** — DRF typed endpoints, Django ORM and transactional constraints, role-scoped queries, secure provider integrations, Celery/background work where useful. Reproducible ML/optimization pipeline, prompt injection and model safety if language-model features added, cache invalidation, API/inference load, weather adapter outage and rollback.

## Stack and roles

**Aptech-aligned stack:** Python, Django, Django REST Framework, MySQL, React/TypeScript, Scikit-learn, OR-Tools, Pandas, local travel/weather data adapters.

**Intended users:** Traveler, trip collaborator, itinerary reviewer, administrator.

## Semester milestones

| Milestone | Work |
|---|---|
| [M1](https://github.com/ahmershahdev/aptech-dism-semester-6-trailhatch/milestones) | Academic eProject requirements, architecture and research |
| [M2](https://github.com/ahmershahdev/aptech-dism-semester-6-trailhatch/milestones) | Secure platform, data model and development foundation |
| [M3](https://github.com/ahmershahdev/aptech-dism-semester-6-trailhatch/milestones) | Traveler profiles, place and trip data |
| [M4](https://github.com/ahmershahdev/aptech-dism-semester-6-trailhatch/milestones) | Itinerary and optimization engine |
| [M5](https://github.com/ahmershahdev/aptech-dism-semester-6-trailhatch/milestones) | Custom ML and recommendations |
| [M6](https://github.com/ahmershahdev/aptech-dism-semester-6-trailhatch/milestones) | Collaboration, exports and website |
| [M7](https://github.com/ahmershahdev/aptech-dism-semester-6-trailhatch/milestones) | Python/Django and MySQL engineering |
| [M8](https://github.com/ahmershahdev/aptech-dism-semester-6-trailhatch/milestones) | Design, security and reliability |
| [M9](https://github.com/ahmershahdev/aptech-dism-semester-6-trailhatch/milestones) | Full branch coverage, E2E and concurrent stress verification |
| [M10](https://github.com/ahmershahdev/aptech-dism-semester-6-trailhatch/milestones) | Aptech submission, final verification and planned publication |

- [Detailed semester roadmap](docs/ROADMAP.md)
- [Architecture and proposed ERD](docs/ARCHITECTURE.md)
- [Security engineering](docs/SECURITY-ENGINEERING.md)
- [Testing, coverage and concurrent-user verification](docs/QUALITY.md)
- [Design and academic showcase](docs/DESIGN.md)
- [Academic submission and publication plan](docs/SUBMISSION.md)
- [Wiki source](docs/wiki/README.md)

## Curriculum and independent project reference

- [Aptech Pakistan HDSE curriculum](https://aptech-education.com.pk/assets/docs/HDSE.pdf#page=2)
- [Aptech semester 6 WanderSync reference](https://github.com/Jasir-ali90/WanderSync)

Use the relevant campus-issued project brief and assessment rubric for exact submission requirements. This project has independent original implementation and branding, inspired by the academic project type.

## Local development and submission

M1 establishes pinned toolchain and clean local fixtures. Final README includes verified build/run commands, actual logo, ERD and architecture, screenshot grid, assessment/demo instructions and measured evidence. No external deployment is required for the planned portfolio release.

[Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Security policy](SECURITY.md) · [Apache-2.0](LICENSE)
