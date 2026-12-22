# Changelog

## v0.2.0 — Destination Journal (2026-12-22)

Private development prerelease of the working Trailhatch application.

### Added

- Global catalogue of 46 destinations and 242 illustrative activities, licensed photography with attribution, search, region filters and pagination.
- Personalized itinerary ranking, route-aware scheduling, live budget previews, itinerary editing and revision history.
- Traveler accounts with one-time six-digit email verification, username availability, password controls, local mail security adapter, Resend integration and configurable Google reCAPTCHA v2/v3.
- Trip collaboration, favorites, revocable links, PDF and iCalendar export.
- Cinematic landing page, horizontal stories, animated 3D train illustration, premium dropdowns and responsive account/planning screens.
- About, contact, privacy, terms, refund and photography credits pages.
- CSRF, nonce CSP, rate limits, scoped ORM queries, transactional revisions, idempotent trip creation, SEO metadata, structured data, sitemap, robots and llms files.
- Reproducible setup, CI, architecture and verification documentation.

### Verified

- 27 automated Django tests; desktop/mobile browser journeys; five and ten concurrent traveler journeys including verification and competing writes.
- All 46 destination pages and media; TypeScript/Vite build; mocked Resend and Google CAPTCHA server adapter tests.
- GitHub Actions SQLite and MySQL 8.4 migration and application checks passed.
- 88% combined measured Python coverage (76.5% branch coverage). The synthetic model evaluated at 78.75% accuracy on 400 holdout examples.

### Development status

Production hosting, real email and CAPTCHA credentials, live travel provider data, and academic assessment remain outstanding. The local application runs independently with SQLite and development provider adapters.
