"""Transactional email delivery with a private development mailbox."""
import json
import urllib.request
import urllib.error
from django.conf import settings
from django.core.mail import EmailMessage


class DeliveryError(Exception):
    pass


def email_configured():
    if settings.EMAIL_TRANSPORT == 'local':
        return settings.DEBUG
    return bool(settings.RESEND_API_KEY and settings.RESEND_FROM_EMAIL)


def send_email(*, recipient, subject, text, idempotency_key, reply_to=None):
    if not email_configured():
        raise DeliveryError('Email delivery is unavailable.')
    if settings.EMAIL_TRANSPORT == 'local':
        message = EmailMessage(subject, text, 'Trailhatch <mail@trailhatch.local>', [recipient], reply_to=[reply_to] if reply_to else None)
        try:
            message.send(fail_silently=False)
        except OSError as error:
            raise DeliveryError('Local mail delivery failed.') from error
        return
    payload = {'from': settings.RESEND_FROM_EMAIL, 'to': [recipient], 'subject': subject, 'text': text}
    if reply_to:
        payload['reply_to'] = reply_to
    request = urllib.request.Request('https://api.resend.com/emails', data=json.dumps(payload).encode(), headers={
        'Authorization': f'Bearer {settings.RESEND_API_KEY}',
        'Content-Type': 'application/json', 'Idempotency-Key': idempotency_key,
        'User-Agent': 'Trailhatch/1.0',
    }, method='POST')
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            result = json.loads(response.read(65536))
            if response.status not in (200, 201, 202) or not result.get('id'):
                raise DeliveryError('Email provider did not accept the message.')
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as error:
        raise DeliveryError('Email provider is temporarily unavailable.') from error
