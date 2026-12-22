from django.conf import settings
from django.core.checks import Tags, Warning, register


@register(Tags.security, deploy=True)
def provider_configuration(app_configs, **kwargs):
    if settings.DEBUG:
        return []
    warnings = []
    if not (settings.RESEND_API_KEY and settings.RESEND_FROM_EMAIL and settings.CONTACT_INBOX):
        warnings.append(Warning('Resend delivery is unavailable in production.', hint='Configure RESEND_API_KEY, RESEND_FROM_EMAIL and CONTACT_INBOX with a verified sender and support inbox.', id='journeys.W001'))
    if not (settings.RECAPTCHA_SITE_KEY and settings.RECAPTCHA_SECRET_KEY and settings.RECAPTCHA_HOSTNAMES):
        warnings.append(Warning('Google reCAPTCHA verification is unavailable in production.', hint='Configure keys for the selected v2 or v3 mode and the permitted hostname.', id='journeys.W002'))
    return warnings
