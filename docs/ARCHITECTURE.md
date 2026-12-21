# Proposed architecture and logical ERD

Personalized itinerary generation, route and schedule optimization, budget planning, weather/places integration, sharing and travel-report export.

Aptech 6th Semester (ADSE-II); planned release 2028-08-01.

## Stack

Python, Django, Django REST Framework, MySQL, React/TypeScript, Scikit-learn, OR-Tools, Pandas, local travel/weather data adapters

The architecture is planned, to be refined in M1 and updated to actual implementation at final review.

```mermaid
flowchart TD
    U[Student / role-based demo users] --> C[React interface]
    C --> A[Django REST application]
    A --> D[Authorization and domain services]
    D --> B[MySQL]
    D --> J[Controlled background work / integrations]
    J --> D
    D --> O[Redacted audit and useful metrics]
```

```mermaid
erDiagram
    USER ||--o{ TRIP : plans
    TRIP ||--o{ ITINERARY_DAY : includes
    ITINERARY_DAY ||--o{ ACTIVITY : schedules
    PLACE ||--o{ ACTIVITY : anchors
    TRIP ||--o{ SHARE_LINK : shares
    TRIP ||--o{ BUDGET_ITEM : estimates
    MODEL_VERSION ||--o{ RECOMMENDATION : produces
    TRIP ||--o{ REVISION : versions
```

## Engineering decisions

- Keep authentication, business policies, validation, data access and presentation boundaries explicit. Model access for Traveler, trip collaborator, itinerary reviewer, administrator. Verify all protected operations on the backend/rules independently of frontend UI.
- Maintain API/schema/contracts, migrations/fixtures or Firebase rule emulator configs, deterministic sample data, offline/error behavior and documented data invariants. Demonstrate concurrency, idempotency, input validation, secure uploads and reproducible local setup.
- Use scoped public data only at publication and no real classmates, institute records, exam grades, credentials or real payments. Use synthetic demo data and original assets.
- Document DFD, use-cases, data dictionary, module boundaries and environment/toolchain in M1. Update diagrams and technical report in M10.
