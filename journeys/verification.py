"""One-time email challenges; atomic verification and resend invalidation."""
import secrets
import uuid
from datetime import timedelta
from django.db import transaction
from django.db.models import F, Q
from django.utils import timezone
from django.utils.crypto import salted_hmac
from .email_service import DeliveryError, send_email
from .models import EmailIdentity


def digest(generation, code):
    return salted_hmac('trailhatch.email.verification', f'{generation}:{code}', algorithm='sha256').hexdigest()


def issue_code(identity):
    now = timezone.now()
    generation = uuid.uuid4()
    code = f'{secrets.randbelow(1000000):06d}'
    changed = EmailIdentity.objects.filter(pk=identity.pk, verified_at__isnull=True, generation=identity.generation).filter(
        Q(last_sent_at__isnull=True) | Q(last_sent_at__lte=now - timedelta(seconds=60))
    ).update(generation=generation, code_digest=digest(generation, code), expires_at=now + timedelta(minutes=10), last_sent_at=now, attempts=0)
    if not changed:
        return False
    try:
        send_email(recipient=identity.email, subject='Your Trailhatch verification code',
                   text=f'Your Trailhatch verification code is {code}. It expires in 10 minutes and can be used once. If you did not request this code, you can ignore this email.',
                   idempotency_key=f'verify/{generation}')
    except DeliveryError:
        EmailIdentity.objects.filter(pk=identity.pk, generation=generation, verified_at__isnull=True).update(code_digest='', expires_at=None, last_sent_at=None)
        raise
    return True


def consume_code(identity, code):
    if len(code) != 6 or not code.isascii() or not code.isdigit():
        return False
    now = timezone.now()
    eligible = EmailIdentity.objects.filter(pk=identity.pk, generation=identity.generation,
                                          verified_at__isnull=True, expires_at__gt=now, attempts__lt=5)
    with transaction.atomic():
        if eligible.filter(code_digest=digest(identity.generation, code)).update(verified_at=now, code_digest='', expires_at=None):
            identity.user.is_active = True
            identity.user.save(update_fields=['is_active'])
            return True
        eligible.update(attempts=F('attempts') + 1)
    return False
