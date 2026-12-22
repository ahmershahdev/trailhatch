# Local setup and deployment

Install Python 3.12–3.14 and Node.js 22 or newer, then clone the [repository](https://github.com/ahmershahdev/trailhatch).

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

Open `http://127.0.0.1:8000`. SQLite, a local CAPTCHA challenge and a file mailbox work without external API credentials. Registration verification messages are saved to `.local/mail/` and expire after ten minutes.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test journeys
.\.venv\Scripts\python.exe manage.py evaluate_model
.\.venv\Scripts\python.exe manage.py collectstatic --noinput
```

## Production configuration

Use the repository's [.env.example](https://github.com/ahmershahdev/trailhatch/blob/main/.env.example) as the environment variable reference. Set production values outside version control.

| Setting | Purpose |
| --- | --- |
| `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `SITE_URL` | Production mode, unique runtime secret, host validation and canonical URL |
| `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST`, `MYSQL_PORT` | MySQL connection |
| `TRAILHATCH_EMAIL_TRANSPORT`, `RESEND_API_KEY`, `RESEND_FROM_EMAIL`, `CONTACT_INBOX` | Resend delivery and support inbox |
| `TRAILHATCH_CAPTCHA_MODE`, `RECAPTCHA_SITE_KEY`, `RECAPTCHA_SECRET_KEY`, `RECAPTCHA_HOSTNAMES`, `RECAPTCHA_MIN_SCORE` | Google reCAPTCHA verification |

Install `requirements-production.txt`, migrate, build the frontend, collect static files and execute `manage.py check --deploy` with production configuration. Configure HTTPS and verify the provider integrations on the intended host before launch.

See [[Security]], [[Implementation]] and [[Quality]] for detailed controls and verification status.
