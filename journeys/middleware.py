import secrets
from django.utils.cache import patch_cache_control
from django.http import HttpResponse
from django.utils import timezone
from django.db.models import F
from django.db import IntegrityError, OperationalError
from datetime import timedelta
import hashlib
import time
from django.conf import settings
from .models import RateWindow


class SecurityHeaders:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.csp_nonce = secrets.token_urlsafe(24)
        response = self.get_response(request)
        nonce = request.csp_nonce
        script_policy = f"'self' 'nonce-{nonce}'" + ('' if request.path.startswith('/admin/') else " 'strict-dynamic'")
        google = getattr(request, 'captcha_required', False) and settings.CAPTCHA_MODE in {'v2', 'v3'}
        if google:
            script_policy += ' https://www.google.com https://www.gstatic.com'
        google_connections = ' https://www.google.com https://www.gstatic.com https://recaptcha.google.com' if google else ''
        frame_policy = 'frame-src https://www.google.com https://recaptcha.google.com; ' if google else "frame-src 'none'; "
        response["Content-Security-Policy"] = (
            f"default-src 'none'; script-src {script_policy}; "
            f"style-src 'self'; img-src 'self' data:{google_connections}; font-src 'self'; connect-src 'self'{google_connections}; "
            + frame_policy +
            "base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none';"
        )
        response["Permissions-Policy"] = "camera=(), microphone=(), geolocation=(), payment=()"
        if not response.has_header('X-Robots-Tag') and (request.path.startswith(('/trips/', '/share/', '/api/', '/account/', '/admin/', '/verify/')) or response.status_code >= 400):
            response['X-Robots-Tag'] = 'noindex, nofollow'
        if response.get("Content-Type", "").startswith("text/html") or request.path.startswith("/api/"):
            patch_cache_control(response, private=True, no_store=True)
        return response


def throttle(request, scope, limit, seconds=60):
    now = timezone.now()
    slot = int(now.timestamp()) // seconds
    actor = str(request.user.pk) if request.user.is_authenticated else request.META.get("REMOTE_ADDR", "unknown")
    key = hashlib.sha256(f"{scope}:{actor}:{slot}".encode()).hexdigest()
    allowed = False
    for attempt in range(4):
        try:
            RateWindow.objects.get_or_create(key=key, defaults={"expires": now + timedelta(seconds=seconds * 2)})
            allowed = RateWindow.objects.filter(key=key, count__lt=limit).update(count=F("count") + 1)
            break
        except (IntegrityError, OperationalError):
            if attempt < 3:
                time.sleep(0.025 * (attempt + 1))
    if not allowed:
        response = HttpResponse("Too many requests. Please try again shortly.", status=429)
        response["Retry-After"] = str(seconds - int(now.timestamp()) % seconds)
        return response
    return None


class AdminThrottle:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == 'POST' and request.path == '/admin/login/':
            if limited := throttle(request, 'admin-auth', 8, 300):
                return limited
        return self.get_response(request)
