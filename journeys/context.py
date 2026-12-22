from django.conf import settings
def site_context(request):
    return {"site_url": settings.SITE_URL, "csp_nonce": getattr(request, "csp_nonce", "")}
