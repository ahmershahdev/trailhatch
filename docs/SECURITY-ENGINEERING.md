# Security and privacy engineering

Trailhatch handles travel plans, future dates, budgets, user accounts and shared itineraries. Protecting these records is a central application requirement.

## Implemented controls

| Area | Controls |
| --- | --- |
| Authentication | Django salted password hashing and validators, scoped session authentication, normalized username and verified unique email identity |
| Email verification | Cryptographically random six-digit codes, keyed digests, ten-minute expiry, generation invalidation, five attempts, sixty-second resend cooldown and atomic single-use activation |
| Anti-abuse | Server-side reCAPTCHA v2/v3 verification when configured, hostname/action checks and v3 score threshold, local challenge in debug, honeypot and database-backed fixed-window throttles |
| Browser security | CSRF protection, generated nonce CSP on HTML, frame restrictions, restricted resource origins, output escaping and secure cookie/HTTPS settings in production |
| Authorization | Owner-based access, explicit viewer/editor collaborator permissions, object-scoped DRF queries and staff-only operations |
| Database integrity | Django ORM parameterization, unique/check constraints, bounded validation, transaction boundaries, request UUID and conditional version updates |
| Share links | Random UUID token, read-only scoped itinerary, database-checked revocation and private/noindex cache rules |
| Secrets | Environment-supplied credentials, ignored local secret/mail/database directories, local development adapters disabled in production |
| Static and data caching | Content-hashed compressed assets, no-store authenticated and nonce-bearing pages, short-lived public SEO metadata cache |
| Provider requests | Fixed provider endpoints, HTTPS, bounded timeouts, server-side keys and safe delivery failures |

## Trust boundaries

```mermaid
flowchart LR
    U["Untrusted browser input"] --> W["Django validation<br/>CSRF · CAPTCHA · rate limits"]
    W --> AUTH["Session identity + object permissions"]
    AUTH --> S["Domain services"]
    S --> DB[("ORM and database")]
    S --> P["Configured external providers"]
    DB --> S
    S --> W
    W --> U
```

The application keeps provider secrets on the server. Public CAPTCHA site keys are exposed only as required to render the widget. The email digest, rather than the original verification code, is stored in the database. Development email messages are written to the Git-ignored private mailbox.

## Local versus production

| Environment | Email | CAPTCHA | Cookies and transport |
| --- | --- | --- | --- |
| Local debug | Private file-based mailbox | Session-bound development challenge | Local HTTP for development |
| Production | Resend verified sender and restricted sending API key | Google v2 or v3 with configured hostname and keys | HTTPS, secure cookies and HSTS |

A deployment check reports unavailable Resend/reCAPTCHA configuration. Real provider keys must be injected by the hosting environment. The local development adapters cannot run with DEBUG disabled.

## Verification and known findings

- Local browser journeys exercised authentication, CAPTCHA challenge, code verification, availability feedback, contact and trip planning.
- Automated tests cover expired and replayed codes, resend, failed delivery, invalid CAPTCHA responses, honeypot, stale writes, unauthorized trip access, validation and provider simulations.
- The five- and ten-client run exercised concurrent creation, verification and competing trip updates.
- Brotli was pinned to the patched 1.2.1 release after advisory review. [Brotli advisory](https://github.com/advisories/GHSA-9v8h-qqgm-4m35)
- ReportLab's transitive Pillow dependency had an ImageMath advisory without a published patched release at review time. The application handles text-based PDF exports and uses no ImageMath division/modulo operations or untrusted image-upload path. [Pillow advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9)

The repository workflow includes digest-verified Git history secret scanning. The exact historical fingerprints in `.gitleaksignore` cover only verified synthetic passwords used in isolated Django tests. The academic security gate also calls for fuller security testing, dependency review, production MySQL validation, recovery exercises and 100% measurable branch coverage before the planned public assessment release.

References: [OWASP ASVS](https://asvs.owasp.org/), [Django deployment checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/), [Google reCAPTCHA verification](https://developers.google.com/recaptcha/docs/verify), [Resend email API](https://resend.com/features/email-api).
