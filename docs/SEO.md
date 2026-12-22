# SEO and discoverability

The intended canonical deployment domain is `https://trailhatch.ahmershah.dev`. The local application renders its public pages server-side so indexing and previews do not depend on React hydration.

## Implemented metadata

| Feature | Behavior |
| --- | --- |
| Titles and descriptions | Route-specific titles and concise descriptions |
| Canonical URLs | Generated from the configured SITE_URL and public route |
| Social previews | Open Graph and Twitter image, title and description |
| Structured data | JSON-LD WebSite, BreadcrumbList and destination information on public destination routes |
| Breadcrumbs | Visible navigation and structured data for public hierarchy |
| Sitemap | 54 public URLs including 46 destination guides, landing page and information pages |
| Robots | Public routes permitted, protected account/trip/admin/API paths excluded |
| Private pages | Noindex/nofollow policy and no-store cache directives |
| llms.txt and llms-full.txt | Public destination and activity descriptions, navigation and data provenance |
| Favicon and brand | Original SVG mark and ICO fallback |

## Rendering and caching

```mermaid
flowchart LR
    D["Curated catalogue"] --> V["Django public views"]
    V --> H["Semantic HTML<br/>Canonical + social + JSON-LD"]
    D --> META["Metadata generator"]
    META --> SEO["sitemap.xml<br/>robots.txt<br/>llms.txt · llms-full.txt"]
    V --> N["Nonce CSP + no-store HTML"]
    S["Static collection"] --> HASH["Content-hashed compressed assets"]
    HASH --> W["WhiteNoise cache delivery"]
```

HTML pages containing per-response security nonces and session-sensitive content use no-store caching. Public SEO files have a short five-minute cache lifetime. Production static files are collected with content-derived filenames, so updated assets receive new URLs and old cached resources do not overwrite new versions.

Regenerate the checked-in public metadata snapshots after catalogue or route changes:

```powershell
.\.venv\Scripts\python.exe manage.py export_seo
.\.venv\Scripts\python.exe manage.py collectstatic --noinput
```

The root sitemap and crawler files reflect the same runtime response generator. Private trip URLs never appear in the sitemap. SEO route and destination media checks were verified locally; indexing, DNS and production crawl validation remain dependent on the public deployment.
