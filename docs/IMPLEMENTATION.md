# Implemented Trailhatch application

Trailhatch is a Django 5.2 application with server-rendered, responsive public and authenticated pages. A React/TypeScript budget preview progressively enhances the planner. Django REST Framework exposes authenticated, object-scoped trip read endpoints. SQLite supports local development and MySQL is the production database configuration.

## Workflow

- Destination discovery with a searchable, region-filtered and paginated catalogue of 46 destinations across six regions and 242 illustrative activities.
- Username and email registration with a one-time six-digit verification code, sign-in, password changes, password strength and visibility controls, live username availability, and staff-only operations dashboard.
- Create, edit, regenerate, add and remove itinerary activities, keep daily notes and view estimates and schematic activity routes.
- Save favorite destinations, grant viewer/editor access to registered travelers, revoke a public read-only share, restore revisions and delete trips.
- Download PDF and iCalendar exports.
- About, contact, privacy, terms, refund policy and photography credits pages. Contact delivery and email verification use a private local mailbox by default and Resend in configured production environments.

## Application data model

```mermaid
erDiagram
    USER ||--o{ TRIP : owns
    USER ||--o{ COLLABORATOR : joins
    TRIP ||--o{ COLLABORATOR : grants
    TRIP ||--o{ REVISION : versions
    USER ||--o{ FAVORITE : saves
    USER ||--o| EMAIL_IDENTITY : verifies
    TRIP {
        uuid id PK
        string destination
        date start
        date end
        int budget
        json itinerary
        int version
        uuid share_token
    }
    REVISION {
        int version
        json itinerary
        json details
    }
```

Trip day/activity schedules are structured JSON snapshots with transactional revisions. Collaborator permissions and destination favorites have uniqueness constraints. A separate database-backed rate counter holds expiring hashed keys for protected operations.

The catalogue, modeled costs and weather ranges are illustrative local fixtures. Actual operating hours, weather, routes and prices need confirmation. The catalogue uses 41 freely licensed Wikimedia photographs, five original generated destination illustrations, and original generated railway artwork. Author and license details are available at `/credits/` and in journeys/photo_credits.json. The recommendation model is a deterministic logistic preference model fitted to synthetic training examples and evaluated against an independently seeded holdout. A checked-in JSON model artifact keeps training off the request path. Regenerate it with python manage.py train_model and evaluate it with python manage.py evaluate_model. The bounded route optimizer searches permutations of available candidate activities within the day's duration and estimated budget. Distances are approximate geographic estimates. The local planner and mail/security adapters work without live provider keys.

## Design

The identity uses a mountain, path and hatch-mark symbol in forest green and pale chartreuse, with locally hosted Manrope and Newsreader licensed under the SIL Open Font License. The revised landing page combines cinematic photography, horizontal destination storytelling, an animated rendered 3D train with pause and reduced-motion support, large typography, and layered cards. Native select inputs are progressively enhanced with keyboard-accessible themed dropdowns, searchable long option lists and synchronized form values. The footer uses three navigation columns with three links each. The visual direction takes inspiration from editorial travel layouts and the [Awwwards mobile usability guidelines](https://www.awwwards.com/mobile-excellence-guidelines.pdf).

## Deployment

Local development starts with SQLite using the README commands. Production requires a managed MySQL service and a WSGI server. Install requirements-production.txt, set the variables in .env.example through the server's environment or secret manager, then run the following.

```sh
cd frontend
npm ci
npm run build
cd ..
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py check --deploy
gunicorn trailhatch.wsgi:application --bind 0.0.0.0:8000
```

Set DJANGO_DEBUG=0 and supply a strong DJANGO_SECRET_KEY, database credentials, and SITE_URL. Terminate HTTPS at the hosting edge and forward traffic only from trusted infrastructure. Set DJANGO_TRUST_HTTPS_PROXY=1 only if that proxy strips and sets X-Forwarded-Proto itself. Enforce an edge request size limit and client IP-based rate limiting there. Schedule python manage.py prune_rates and clearsessions to remove expired records. Configure database backups and verify their restoration before production.

### Email and CAPTCHA configuration

In default local development, the application uses a session-bound arithmetic challenge and Django's file-based email backend. The verification and contact messages are written to `.local/mail/`, which is excluded from Git and outside the static directory. A local registration code is available only from that private mailbox. Existing username-only accounts remain usable; newly registered accounts require a verified email.

For production, configure `TRAILHATCH_EMAIL_TRANSPORT=resend`, `RESEND_API_KEY`, a verified `RESEND_FROM_EMAIL`, and `CONTACT_INBOX`. Use a Resend sending-access API key. The provider client sends HTTPS requests with a bounded timeout and idempotency key for verification messages. Configure `TRAILHATCH_CAPTCHA_MODE=v2` or `v3`, the corresponding `RECAPTCHA_SITE_KEY`, `RECAPTCHA_SECRET_KEY`, and `RECAPTCHA_HOSTNAMES`. The v3 verifier also requires the expected action and configured minimum score (default 0.5). The application uses the official Google script and verifies the response on the server. Local security/email adapters are rejected when DEBUG is disabled. The deployment check reports missing live service configuration. [Resend email API](https://resend.com/features/email-api) · [Google reCAPTCHA verification](https://developers.google.com/recaptcha/docs/verify)

## Security and caching

- Django session authentication, password hashing/validation, CSRF tokens, secure HTTP-only cookies and production HTTPS/HSTS.
- Nonce CSP regenerated for each HTML response, self-hosted fonts/resources, frame restrictions and no user-supplied scripts.
- ORM parameterization, bounded form inputs, object-level ownership and collaborator policies, version-conditional writes inside transactions and unique revision constraints.
- Database-backed atomic fixed-window rate limiting on authentication, creation, edits, favorite changes, exports and authenticated API reads.
- Email verification challenges use cryptographically random six-digit codes, secret-keyed hashes, ten-minute expiry, a five-attempt limit, a one-minute resend cooldown and transactional single-use activation. A new generation invalidates older codes. Registration, login, verification and contact forms use CSRF, a honeypot and CAPTCHA verification. Username checks are rate limited, debounced and validated again at submission.
- Trip creation request UUID makes repeated submissions idempotent. Competing writes reject stale revisions. Public link tokens are random and revocation is checked directly against the database.
- HTML and authenticated API responses are not stored in shared browser/proxy caches. WhiteNoise hashes static assets at collection time and serves compressed immutable versions. Public SEO files have a five-minute TTL. Destination data and the synthetic model are versioned with application source.
- Public metadata, canonical links, JSON-LD, breadcrumb navigation, robots, sitemap and public llms endpoints are generated using the configured canonical site.
- Run python manage.py export_seo to regenerate checked-in public metadata files from the same runtime responses.

## Verification evidence

- Django system checks and migrations passed. Production deployment checks correctly warned about the intentionally absent provider credentials and passed with synthetic configuration for the check only. No live email or CAPTCHA credentials were used.
- All 27 automated Django tests passed, including local CAPTCHA replay/honeypot handling, verification expiry, one-time use, resend, failed delivery, availability and mocked Resend and reCAPTCHA v2/v3 adapters. The measured Python coverage is 985/1,077 lines (91.5%), 231/302 branches (76.5%), and 88% combined. This excludes generated migrations and test source. The academic target of 100% branch coverage remains outstanding.
- The React/TypeScript production build succeeded. The Chrome desktop/mobile smoke journey completed the custom dropdown, story scroll, train motion, username check, password visibility and strength, local mailbox email verification, contact, all public information pages, planner and trip generation without critical JavaScript or CSP errors. Provider-mode HTML responses were checked for the Google script, nonce CSP, widget placement and secret isolation. Live Google widget rendering and live Resend delivery await real keys.
- The isolated SQLite load test passed five and ten concurrent traveler journeys in 17.19 seconds, including registration, email delivery through the local mailbox, verification and competing edits. The test rejected stale writes with HTTP 409.
- 400 independently seeded synthetic preference examples yielded 78.75% classification accuracy against a 54% majority baseline and 0.487 log loss. This measures synthetic model behavior only.
- npm audit reported zero advisories. The Python dependency review identified a critical Brotli advisory, resolved by pinning the patched 1.2.1 release. [Brotli advisory](https://github.com/advisories/GHSA-9v8h-qqgm-4m35)
- ReportLab's transitive Pillow dependency has a moderate ImageMath advisory with no published patched release at review time. Trailhatch accepts no image uploads and never invokes the vulnerable ImageMath division/modulo operations. [Pillow advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9)

Reproduce the Python coverage report with requirements-dev.txt and:

```powershell
python -m coverage run --branch --source=journeys,trailhatch --omit='*/migrations/*,*/tests.py' manage.py test journeys
python -m coverage report --show-missing
```

The measured local report also includes the model training/evaluation, SEO export and WSGI initialization commands via coverage append. The load script can run against an isolated loopback server using DJANGO_SQLITE_PATH and TRAILHATCH_TEST_ORIGIN. Execute `python scripts/smoke_load.py --groups 5 10` against that server to reproduce the concurrent account, planner and competing-edit journeys.

## Assessment and integrations

The campus brief, faculty review and final academic submission are external assessment activities. The academic roadmap also calls for live travel provider data, scikit-learn/OR-Tools research variants, measured MySQL load tests and complete branch coverage. The application uses a self-contained preference model, a bounded permutation optimizer and illustrative travel data. The published legal-policy drafts describe the current free planning application and require review before a public commercial release. Production hosting, DNS setup, real external provider configuration and public release remain owner-controlled.
