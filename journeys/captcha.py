"""Verify Google reCAPTCHA or an isolated local challenge."""
import json
import secrets
import time
import urllib.parse
import urllib.request
import urllib.error
from django.conf import settings


def captcha_context(request, action):
    request.captcha_required = True
    context = {'captcha_mode': settings.CAPTCHA_MODE, 'captcha_action': action, 'captcha_site_key': settings.RECAPTCHA_SITE_KEY}
    if settings.CAPTCHA_MODE == 'local' and settings.DEBUG:
        now = int(time.time())
        challenges = {key: value for key, value in request.session.get('local_captchas', {}).items() if value['expires'] > now}
        challenges = dict(list(challenges.items())[-9:])
        first, second = secrets.randbelow(9) + 1, secrets.randbelow(9) + 1
        token = secrets.token_urlsafe(24)
        challenges[token] = {'answer': str(first + second), 'action': action, 'expires': now + 600}
        request.session['local_captchas'] = challenges
        context.update(captcha_token=token, captcha_question=f'{first} + {second}')
    return context


def verify_captcha(request, action):
    if request.POST.get('website', ''):
        return False
    if settings.CAPTCHA_MODE == 'local':
        if not settings.DEBUG:
            return False
        challenges = request.session.get('local_captchas', {})
        challenge = challenges.pop(request.POST.get('local_captcha_token', ''), None)
        request.session['local_captchas'] = challenges
        return bool(challenge and challenge['expires'] > int(time.time()) and challenge['action'] == action
                    and secrets.compare_digest(challenge['answer'].encode(), request.POST.get('local_captcha_answer', '').strip().encode()))
    token = request.POST.get('g-recaptcha-response', '')
    if not settings.RECAPTCHA_SECRET_KEY or not settings.RECAPTCHA_SITE_KEY or not token or len(token) > 4096:
        return False
    data = urllib.parse.urlencode({'secret': settings.RECAPTCHA_SECRET_KEY, 'response': token}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request('https://www.google.com/recaptcha/api/siteverify', data=data, method='POST'), timeout=8) as response:
            result = json.loads(response.read(32768))
        if result.get('success') is not True or result.get('hostname', '').lower() not in settings.RECAPTCHA_HOSTNAMES:
            return False
        if settings.CAPTCHA_MODE == 'v3':
            score = result.get('score')
            return result.get('action') == action and isinstance(score, (int, float)) and score >= settings.RECAPTCHA_MIN_SCORE
        return True
    except (urllib.error.URLError, TimeoutError, ValueError, OSError, AttributeError, TypeError):
        return False
