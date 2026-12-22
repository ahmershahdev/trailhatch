# Architecture and data model

Trailhatch uses a modular Django web application with server-rendered screens, a progressively enhanced React/TypeScript budget preview, and authenticated Django REST Framework endpoints. The application is designed to run locally with SQLite and use MySQL for production.

## System architecture

```mermaid
flowchart TD
    U["Traveler / collaborator / administrator"] --> UI["Django HTML templates<br/>JavaScript · React budget preview"]
    UI --> EDGE["Security middleware<br/>Session · CSRF · nonce CSP · rate limits"]
    EDGE --> V["Django views + DRF endpoints"]
    V --> AU["Account and verification services"]
    V --> TR["Trip services<br/>Object permissions · revisions"]
    V --> CAT["Destination catalogue<br/>Public SEO"]
    AU --> EMAIL["Resend / local mailbox"]
    AU --> CAPTCHA["Google reCAPTCHA v2/v3<br/>Local challenge adapter"]
    TR --> ML["Synthetic preference model"]
    ML --> OPT["Bounded route optimizer"]
    CAT --> OPT
    TR --> EX["PDF and iCalendar"]
    AU --> ORM["Django ORM"]
    TR --> ORM
    ORM --> DB[("SQLite local / MySQL production")]
    UI -.-> STATIC["WhiteNoise compressed static assets"]
```

| Boundary | Responsibilities |
| --- | --- |
| Presentation | Django templates, responsive interaction, native and enhanced dropdowns, React budget preview |
| Request boundary | Django security/session/CSRF middleware, nonce CSP, rate limits, validation |
| Account services | Password authentication, unique normalized email identity, single-use verification, Resend and CAPTCHA adapters |
| Trip services | Ownership and collaborator permissions, transactional edits, revision restoration, share-token revocation |
| Planning | Preference scoring, bounded route ordering, daily budget and itinerary calculation |
| Data | Django ORM, unique/check constraints, SQLite development, MySQL production |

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
        string password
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
        string title
        string destination
        date start
        date end
        int travelers
        int budget
        string interests
        string pace
        boolean accessibility
        json itinerary
        int version
        uuid share_token UK
        datetime created
        datetime updated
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
        datetime created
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

### Data dictionary

- **User and EmailIdentity** — Django authentication user, normalized unique email for new accounts, verification timestamp and generation-specific hashed challenge. Passwords use Django password hashing.
- **Trip** — UUID, owner, destination slug, structured traveler preferences, schedule JSON, optimistic version and optional random public share token. Date, traveler and positive-budget constraints are enforced by the database.
- **Revision** — immutable itinerary and trip-detail snapshot for each unique trip/version pair.
- **Collaborator** — one unique user/trip relationship with a viewer or editor permission.
- **Favorite** — one unique user/destination pair.
- **RateWindow** — expiring counters indexed by hashed scope and identity.
- **Destination catalogue** — versioned Python data containing 46 destinations and 242 activities. Trip/favorite slugs refer to this catalogue.
- **Itinerary** — structured JSON day/activity snapshot, including schedule time, activity category, approximate coordinates, cost, duration and estimated transfer time.

Django manages its own session, group, permission, content type and migration records alongside this application model.

## Verified account workflow

```mermaid
sequenceDiagram
    participant U as Traveler
    participant W as Django account view
    participant C as CAPTCHA adapter
    participant DB as Database
    participant E as Email adapter

    U->>W: Register with username and email
    W->>C: Verify security challenge
    C-->>W: Accepted or rejected
    W->>DB: Create inactive user and unique identity
    W->>DB: Store hashed code, generation and expiry
    W->>E: Send random six-digit code
    E-->>U: Verification email
    U->>W: Submit code and security challenge
    W->>DB: Conditional single-use verification
    DB-->>W: Activate account in transaction
    W-->>U: Authenticated trip dashboard
```

The local mail adapter writes messages to the ignored private mailbox directory. Production uses Resend. Google reCAPTCHA v2/v3 verifies server-side when configured; the development challenge is available only in debug mode.

## Trip generation and concurrency

```mermaid
sequenceDiagram
    participant U as Traveler
    participant V as Trip view
    participant P as Planner
    participant DB as Database
    U->>V: Submit preferences and request UUID
    V->>P: Validate and generate itinerary
    P-->>V: Scheduled activities and estimates
    V->>DB: Transactional trip + revision creation
    DB-->>V: Trip version 1
    V-->>U: Itinerary workspace
    par Competing edit A
      U->>V: Edit with version 1
      V->>DB: Conditional update where version = 1
      DB-->>V: Version 2 + revision
    and Competing edit B
      U->>V: Edit with version 1
      V->>DB: Conditional update where version = 1
      DB-->>V: Stale version, no mutation
      V-->>U: HTTP 409 Conflict
    end
```

The recommendation artifact is fitted offline from synthetic examples. Candidate activities are ranked by interests, affordability, duration and mobility preference. The route planner searches bounded permutations, respects the day constraint and available activity budget, and uses approximate geographic transfer estimates.

## Application routes

| Route | Access |
| --- | --- |
| `/`, `/explore/`, `/explore/<slug>/` | Public catalogue and destination information |
| `/register/`, `/login/`, `/verify/` | Protected account flows |
| `/api/username-availability/` | Rate-limited public availability check |
| `/trips/`, `/trips/new/`, `/trips/<uuid>/` | Authenticated and object-scoped |
| `/trips/<uuid>/edit/`, `/trips/<uuid>/details/` | Authorized write operations |
| `/trips/<uuid>/export/<format>/` | Authorized PDF/iCalendar export |
| `/share/<token>/` | Revocable public read-only itinerary |
| `/api/trips/`, `/api/trips/<uuid>/` | Authenticated JSON with object-level authorization |
| `/account/`, `/admin/` | Account settings / staff operations |
| `/about/`, `/contact/`, `/privacy-policy/`, `/terms-of-service/`, `/refund-policy/`, `/credits/` | Public information and protected contact submission |

## Development and assessment

The implementation uses local curated estimates and a synthetic ranking model. MySQL service integration, live travel data, real provider credentials, final campus assessment and public deployment are future verification activities under the academic roadmap.
