# Trailhatch — Aptech 6th semester roadmap

**Term:** ADSE-II. **Planned public date:** 2028-08-01. Each milestone tracks two scoped workstreams. The final milestone carries the planned date, and intermediate milestone dates depend on the campus project schedule and progress.

## M1 - Academic eProject requirements, architecture and research

- [ ] Review the assigned Aptech semester eProject brief and faculty rubric. Confirm requirements, original user journeys, roles and academic deliverables (SRS, DFD, UML/ERD, test matrix, demo and presentation). Research at least three relevant product design examples and use original design.
- [ ] Establish pinned stack toolchain, modular architecture, API and data model, threat model, local fixtures, documentation and CI. Plan public date without changing private repo access. Stack: Python, Django, Django REST Framework, MySQL, React/TypeScript, Scikit-learn, OR-Tools, Pandas, local travel/weather data adapters.

**Exit criteria:** Verify both workstreams with actual deliverables, applicable tests and documentation. Follow the campus assessment requirements and preserve validation evidence.

## M2 - Secure platform, data model and development foundation

- [ ] Implement authentication/verified unique email and disposable-domain policy where accounts exist, password and MFA where appropriate, role/object-level access, secure session lifecycle, typed validation, migrations and seeds.
- [ ] Initialize secure APIs and stack-specific access rules, CSRF/CSP for web surfaces, rate limits/throttling, audit trail, idempotency, safe uploads and quarantine, secure secrets, test harness and reproducible local development.

**Exit criteria:** Verify both workstreams with actual deliverables, applicable tests and documentation. Follow the campus assessment requirements and preserve validation evidence.

## M3 - Traveler profiles, place and trip data

- [ ] Verified account roles, travel preferences, trip setup (dates, budget, group, accessibility), destinations and place catalogue with provenance.
- [ ] Travel dataset and provider adapters, weather/places fixtures, map constraints, data ingestion, validation, cache and privacy.

**Exit criteria:** Verify both workstreams with actual deliverables, applicable tests and documentation. Follow the campus assessment requirements and preserve validation evidence.

## M4 - Itinerary and optimization engine

- [ ] Structured requirements and day/activity model, schedule and route optimization using constraints, travel times, opening windows and budget tracking.
- [ ] Editable itinerary builder, alternative routes and budgets, conflict warnings, itinerary scoring with explanation and deterministic local fixtures.

**Exit criteria:** Verify both workstreams with actual deliverables, applicable tests and documentation. Follow the campus assessment requirements and preserve validation evidence.

## M5 - Custom ML and recommendations

- [ ] Train/evaluate content or preference ranking and cost/interest models using licensed or synthetic datasets, holdout and baseline metrics.
- [ ] Personalized suggestions, model inference and feedback, constrained plan proposals, clear live/cache/demo provenance and safe model failures.

**Exit criteria:** Verify both workstreams with actual deliverables, applicable tests and documentation. Follow the campus assessment requirements and preserve validation evidence.

## M6 - Collaboration, exports and website

- [ ] Trip sharing and collaborator permissions, revocable public link, itinerary edits and revision history, PDF/ICS exports, notification and favorites.
- [ ] Trip dashboard, maps and accessible responsive UI, destination browsing, budget visuals, admin data controls and reports.

**Exit criteria:** Verify both workstreams with actual deliverables, applicable tests and documentation. Follow the campus assessment requirements and preserve validation evidence.

## M7 - Python/Django and MySQL engineering

- [ ] DRF typed endpoints, Django ORM and transactional constraints, role-scoped queries, secure provider integrations, Celery/background work where useful.
- [ ] Reproducible ML/optimization pipeline, prompt injection and model safety if language-model features added, cache invalidation, API/inference load, weather adapter outage and rollback.

**Exit criteria:** Verify both workstreams with actual deliverables, applicable tests and documentation. Follow the campus assessment requirements and preserve validation evidence.

## M8 - Design, security and reliability

- [ ] Complete original responsive/mobile design, purposeful interaction, dark/light themes, accessibility, loading/error/404/offline and recovery states. Public-page SEO, canonical slugs, JSON-LD, breadcrumbs, cache invalidation, gzip/Brotli, safe llms files where website is applicable.
- [ ] Review ASVS/MASVS as relevant, unauthorized access, injection, replay, race, corrupt/malicious file handling and scanner fail-closed, throttling and abuse, dependency/secret/container scans, logs, recovery and domain-specific risk. Traveler preferences/location privacy, unauthorized shared links, invalid budget or time schedules, SSRF/provider key leak, prompt injection or hallucinated travel information, unsafe external provider data. Use clearly marked data and planning suggestions, not physical safety assurances.

**Exit criteria:** Verify both workstreams with actual deliverables, applicable tests and documentation. Follow the campus assessment requirements and preserve validation evidence.

## M9 - Full branch coverage, E2E and concurrent stress verification

- [ ] Require 100% first-party branch coverage across authored layers, with transparent generated/vendor-only exclusions and explicit uncovered-tool limitations. Gate Django/Python with pytest coverage.py --branch and authored React/TypeScript branch coverage. Use actual MySQL integration, model evaluation with held-out data, optimizer constraint/property tests and provider adapter simulations. Maintain role/task-to-test matrix, unit/integration/property tests and Playwright for browser/native E2E for mobile.
- [ ] Run complete role-based journeys with 5 then 10 independent concurrent local users/clients, including competing writes, failures and reconnect. Run smoke, load/stress/spike/soak tests, Docker/emulator service recovery, fix defects, add regressions and rerun. Record actual results.

**Exit criteria:** Verify both workstreams with actual deliverables, applicable tests and documentation. Follow the campus assessment requirements and preserve validation evidence.

## M10 - Aptech submission, final verification and planned publication

- [ ] Complete institute-required SRS, DFD/ERD/UML, test reports, exact setup/demo guide, presentation deck and submission artifacts where specified. Re-run full CI, coverage, E2E/native, 5/10 users, security, backups and stress tests after fixes. Document measured results and final assessment date.
- [ ] Finalize original logo, actual 2x2 or 3x3 screenshot grid with captions/alt text, accurate tech stack/architecture diagrams and README/wiki, public llms files and release notes. Planned public release: 2028-08-01. Keep repo private until the owner authorizes visibility change and verifies no personal student records, faculty material or secrets are exposed. Publish only original eligible content.

**Exit criteria:** Verify both workstreams with actual deliverables, applicable tests and documentation. Follow the campus assessment requirements and preserve validation evidence.

