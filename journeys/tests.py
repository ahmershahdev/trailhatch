from datetime import timedelta
import uuid
from io import StringIO
from unittest.mock import patch, MagicMock
from pathlib import Path
import json
import re
from django.contrib.auth.models import User
from django.core import mail
from django.core.management import call_command
from django.db import OperationalError
from django.test import TestCase, SimpleTestCase, Client, RequestFactory, override_settings
from django.urls import reverse
from django.utils import timezone
from .models import Trip, Revision, RateWindow, EmailIdentity
from .planning import estimate, plan_trip
from .catalog import CATALOG, DESTINATIONS
from .captcha import verify_captcha
from .email_service import send_email, DeliveryError
from .verification import issue_code, consume_code
from .checks import provider_configuration


def challenge(client, path):
    response = client.get(path)
    first, second = response.context['captcha_question'].split(' + ')
    return {'local_captcha_token': response.context['captcha_token'], 'local_captcha_answer': str(int(first) + int(second))}


@override_settings(
    DEBUG=True, CAPTCHA_MODE='local', EMAIL_TRANSPORT='local', EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'],
    STORAGES={'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
              'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'}},
)
class JourneyTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("traveler", password="local-test-pass-135")
        self.other = User.objects.create_user("companion", password="local-test-pass-246")
        self.client.force_login(self.owner)
        tomorrow = timezone.localdate() + timedelta(days=1)
        self.data = {"title": "Mountain trip", "destination": "dolomites", "start": tomorrow,
                     "end": tomorrow + timedelta(days=2), "travelers": 2, "budget": 800,
                     "interests": "nature", "pace": "regular", "request_id": uuid.uuid4()}

    def create(self):
        response = self.client.post(reverse("create_trip"), self.data)
        self.assertEqual(response.status_code, 302)
        return Trip.objects.get()

    def test_public_pages_and_seo(self):
        client = Client()
        for path in ["/", "/explore/", "/explore/kyoto/", "/robots.txt", "/sitemap.xml", "/llms.txt", "/llms-full.txt", '/about/', '/contact/', '/privacy-policy/', '/terms-of-service/', '/refund-policy/', '/credits/']:
            response = client.get(path)
            self.assertEqual(response.status_code, 200, path)
        first, second = client.get("/"), client.get("/")
        self.assertNotEqual(first["Content-Security-Policy"], second["Content-Security-Policy"])
        self.assertIn("no-store", first["Cache-Control"])
        self.assertContains(first, "application/ld+json")
        self.assertContains(client.get("/sitemap.xml"), "https://trailhatch.ahmershah.dev/explore/kyoto/")
        self.assertContains(client.get('/explore/kyoto/'), 'trailhatch/images/kyoto.webp')
        self.assertEqual(client.get("/explore/unknown/").status_code, 404)

    def test_plan_revision_and_access(self):
        trip = self.create()
        self.assertEqual(len(trip.itinerary), 3)
        self.assertLessEqual(estimate(trip)["total"], trip.budget)
        self.assertEqual(trip.revisions.count(), 1)
        self.assertEqual(self.client.get(reverse("trip", args=[trip.pk])).status_code, 200)
        self.assertEqual(self.client.get('/api/trips/').json()[0]['id'], str(trip.pk))
        self.assertEqual(self.client.get(f'/api/trips/{trip.pk}/').status_code, 200)
        url = reverse("mutate_trip", args=[trip.pk])
        self.assertEqual(self.client.post(url, {"action": "note", "version": 1, "day": 0, "note": "Meet at 9"}).status_code, 302)
        self.assertEqual(self.client.post(url, {"action": "note", "version": 1, "day": 0, "note": "Stale"}).status_code, 409)
        trip.refresh_from_db()
        self.assertEqual(trip.itinerary[0]["note"], "Meet at 9")
        self.assertEqual(trip.version, 2)
        self.assertEqual(trip.revisions.count(), 2)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse("trip", args=[trip.pk])).status_code, 404)
        self.assertEqual(self.client.get(f"/api/trips/{trip.pk}/").status_code, 404)
        self.assertEqual(self.client.post(url, {"action": "delete", "version": 2}).status_code, 404)

    def test_sharing_collaboration_and_exports(self):
        trip = self.create()
        url = reverse("mutate_trip", args=[trip.pk])
        self.assertEqual(self.client.post(url, {"action": "publish", "version": 1}).status_code, 302)
        trip.refresh_from_db()
        share = reverse("shared", args=[trip.share_token])
        self.assertEqual(Client().get(share).status_code, 200)
        self.assertEqual(self.client.post(url, {"action": "invite", "version": 2, "username": "companion", "permission": "view"}).status_code, 302)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse("trip", args=[trip.pk])).status_code, 200)
        self.assertEqual(self.client.post(url, {"action": "regenerate", "version": 3}).status_code, 404)
        self.assertContains(self.client.get(reverse("export", args=[trip.pk, "ics"])), "BEGIN:VCALENDAR")
        pdf = self.client.get(reverse("export", args=[trip.pk, "pdf"]))
        self.assertTrue(pdf.content.startswith(b"%PDF"))
        self.client.force_login(self.owner)
        self.assertEqual(self.client.post(url, {"action": "revoke", "version": 3}).status_code, 302)
        self.assertEqual(Client().get(share).status_code, 404)

    def test_csrf_and_validation(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.owner)
        self.assertEqual(client.post(reverse("create_trip"), self.data).status_code, 403)
        self.data["budget"] = -10
        self.assertEqual(self.client.post(reverse("create_trip"), self.data).status_code, 200)
        self.assertFalse(Trip.objects.exists())

    def test_throttle(self):
        client = Client()
        for _ in range(8):
            self.assertEqual(client.post("/login/", {"username": "invalid", "password": "wrong"}).status_code, 200)
        self.assertEqual(client.post("/login/", {"username": "invalid", "password": "wrong"}).status_code, 429)

    def test_idempotent_trip_creation(self):
        trip = self.create()
        duplicate = self.client.post(reverse('create_trip'), self.data)
        self.assertRedirects(duplicate, reverse('trip', args=[trip.pk]), fetch_redirect_response=False)
        self.assertEqual(Trip.objects.count(), 1)
        self.assertEqual(Revision.objects.count(), 1)

    def test_edit_details_and_restore_revision(self):
        trip = self.create()
        data = {**self.data, 'title': 'A revised plan', 'budget': 1000, 'version': 1}
        response = self.client.post(reverse('edit_details', args=[trip.pk]), data)
        self.assertEqual(response.status_code, 302)
        trip.refresh_from_db()
        self.assertEqual(trip.title, 'A revised plan')
        self.assertEqual(trip.budget, 1000)
        response = self.client.post(reverse('mutate_trip', args=[trip.pk]), {'action': 'restore', 'restore_version': 1, 'version': 2})
        self.assertEqual(response.status_code, 302)
        trip.refresh_from_db()
        self.assertEqual(trip.title, 'Mountain trip')
        self.assertEqual(trip.budget, 800)

    def test_registration_login_and_safe_redirect(self):
        client = Client()
        response = client.post('/register/', {'username': 'newguest', 'email': 'newguest@example.test', 'password1': 'Oceanic-trek-9821', 'password2': 'Oceanic-trek-9821', 'next': 'https://example.invalid', **challenge(client, '/register/')})
        self.assertRedirects(response, '/verify/', fetch_redirect_response=False)
        user = User.objects.get(username='newguest')
        self.assertFalse(user.is_active)
        self.assertEqual(client.get('/trips/').status_code, 302)
        code = re.search(r'code is (\d{6})', mail.outbox[-1].body).group(1)
        response = client.post('/verify/', {'code': code, 'action': 'verify', **challenge(client, '/verify/')})
        self.assertRedirects(response, '/trips/', fetch_redirect_response=False)
        user.refresh_from_db()
        self.assertTrue(user.is_active)
        self.assertIsNotNone(user.email_identity.verified_at)
        self.assertEqual(client.get('/trips/').status_code, 200)
        self.assertEqual(client.post('/logout/').status_code, 302)
        response = client.post('/login/', {'username': 'newguest', 'password': 'Oceanic-trek-9821', 'next': '/trips/new/?destination=hunza', **challenge(client, '/login/')})
        self.assertRedirects(response, '/trips/new/?destination=hunza', fetch_redirect_response=False)

    def test_local_captcha_replay_honeypot_and_username_check(self):
        client = Client()
        proof = challenge(client, '/register/')
        data = {'username': 'captcha-test', 'email': 'captcha@example.test', 'password1': 'Mountain-trek-8459', 'password2': 'Mountain-trek-8459'}
        response = client.post('/register/', {**data, **proof, 'website': 'https://spam.example'})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='captcha-test').exists())
        proof = challenge(client, '/register/')
        response = client.post('/register/', {**data, **proof})
        self.assertRedirects(response, '/verify/', fetch_redirect_response=False)
        self.assertEqual(client.post('/register/', {**data, **proof}).status_code, 200)
        self.assertEqual(client.get('/api/username-availability/', {'username': 'TRAVELER'}).json(), {'valid': True, 'available': False})
        self.assertEqual(client.get('/api/username-availability/', {'username': 'brandnew'}).json(), {'valid': True, 'available': True})
        self.assertFalse(client.get('/api/username-availability/', {'username': '<script>'}).json()['valid'])

    def test_contact_local_delivery(self):
        client = Client()
        payload = {'name': 'Local Traveler', 'email': 'traveler@example.test', 'subject': 'planning', 'message': 'I need help with a trip plan.'}
        self.assertEqual(client.post('/contact/', {**payload, **challenge(client, '/contact/'), 'website': 'bot'}).status_code, 200)
        self.assertEqual(len(mail.outbox), 0)
        response = client.post('/contact/', {**payload, **challenge(client, '/contact/')})
        self.assertRedirects(response, '/contact/', fetch_redirect_response=False)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('I need help with a trip plan.', mail.outbox[0].body)

    def test_verification_expiry_resend_and_single_use(self):
        user = User.objects.create_user('pending-account', email='pending@example.test', password='Local-test-12345', is_active=False)
        identity = EmailIdentity.objects.create(user=user, email=user.email)
        with patch('journeys.verification.secrets.randbelow', return_value=123456):
            self.assertTrue(issue_code(identity))
        identity.refresh_from_db()
        self.assertNotEqual(identity.code_digest, '123456')
        self.assertFalse(issue_code(identity))
        self.assertFalse(consume_code(identity, '111111'))
        identity.refresh_from_db()
        self.assertEqual(identity.attempts, 1)
        EmailIdentity.objects.filter(pk=identity.pk).update(expires_at=timezone.now()-timedelta(seconds=1), last_sent_at=timezone.now()-timedelta(minutes=11))
        identity.refresh_from_db()
        self.assertFalse(consume_code(identity, '123456'))
        with patch('journeys.verification.secrets.randbelow', return_value=654321):
            self.assertTrue(issue_code(identity))
        identity.refresh_from_db()
        self.assertFalse(consume_code(identity, '123456'))
        self.assertTrue(consume_code(identity, '654321'))
        identity.refresh_from_db()
        self.assertFalse(consume_code(identity, '654321'))
        user.refresh_from_db()
        self.assertTrue(user.is_active)

    def test_pending_account_can_resume_and_reject_five_wrong_codes(self):
        user = User.objects.create_user('resume-user', email='resume@example.test', password='Resume-local-9801', is_active=False)
        identity = EmailIdentity.objects.create(user=user, email=user.email)
        with patch('journeys.verification.secrets.randbelow', return_value=987654):
            issue_code(identity)
        identity.refresh_from_db()
        for _ in range(5):
            self.assertFalse(consume_code(identity, '111111'))
        self.assertFalse(consume_code(identity, '987654'))
        identity.refresh_from_db()
        self.assertEqual(identity.attempts, 5)
        client = Client()
        result = client.post('/login/', {'username': 'resume-user', 'password': 'Resume-local-9801', **challenge(client, '/login/')})
        self.assertRedirects(result, '/verify/', fetch_redirect_response=False)
        EmailIdentity.objects.filter(pk=identity.pk).update(last_sent_at=timezone.now() - timedelta(minutes=2))
        with patch('journeys.verification.secrets.randbelow', return_value=135790):
            response = client.post('/verify/', {'action': 'resend', **challenge(client, '/verify/')})
        self.assertRedirects(response, '/verify/', fetch_redirect_response=False)
        response = client.post('/verify/', {'action': 'verify', 'code': '135790', **challenge(client, '/verify/')})
        self.assertRedirects(response, '/trips/', fetch_redirect_response=False)

    def test_email_delivery_failure_clears_challenge(self):
        user = User.objects.create_user('pending-failure', email='failure@example.test', password='Local-pass-7314', is_active=False)
        identity = EmailIdentity.objects.create(user=user, email=user.email)
        with patch('journeys.verification.send_email', side_effect=DeliveryError('unavailable')):
            with self.assertRaises(DeliveryError):
                issue_code(identity)
        identity.refresh_from_db()
        self.assertEqual(identity.code_digest, '')
        self.assertIsNone(identity.expires_at)
        self.assertIsNone(identity.last_sent_at)
        self.assertTrue(issue_code(identity))

    def test_catalogue_has_46_complete_destinations(self):
        self.assertEqual(len(DESTINATIONS), 46)
        self.assertEqual(len(CATALOG), 46)
        for destination in DESTINATIONS:
            self.assertIsInstance(destination.daily, int)
            self.assertGreaterEqual(len(destination.places), 4)
            self.assertTrue(Path(f'static/trailhatch/images/{destination.image}.webp').exists(), destination.slug)
        self.assertContains(self.client.get('/explore/'), '46 destinations')

    def test_account_password_change(self):
        self.assertEqual(self.client.get('/account/').status_code, 200)
        response = self.client.post('/account/', {'old_password': 'local-test-pass-135', 'new_password1': 'Mountain-trails-5841', 'new_password2': 'Mountain-trails-5841'})
        self.assertRedirects(response, '/account/', fetch_redirect_response=False)
        self.owner.refresh_from_db()
        self.assertTrue(self.owner.check_password('Mountain-trails-5841'))
        self.assertEqual(self.client.get('/trips/').status_code, 200)

    def test_staff_only_operations(self):
        trip = self.create()
        self.assertEqual(self.client.get('/admin/').status_code, 302)
        staff = User.objects.create_superuser('operations', password='local-admin-12345')
        self.client.force_login(staff)
        self.assertEqual(self.client.get('/admin/').status_code, 200)
        self.assertEqual(self.client.get('/admin/journeys/trip/').status_code, 200)
        self.assertEqual(self.client.post(f'/admin/journeys/trip/{trip.pk}/delete/').status_code, 403)

    def test_favorites_and_search(self):
        url = reverse('favorite', args=['kyoto'])
        self.assertEqual(self.client.post(url, {'action': 'add'}).status_code, 302)
        self.assertEqual(self.client.post(url, {'action': 'add'}).status_code, 302)
        self.assertContains(self.client.get('/trips/'), 'Kyoto')
        self.assertEqual(self.client.post(url, {'action': 'remove'}).status_code, 302)
        self.assertNotContains(self.client.get('/trips/'), 'Kyoto')
        self.assertContains(self.client.get('/explore/?q=Kyoto&region=Asia'), 'Kyoto')
        self.assertNotContains(self.client.get('/explore/?q=Kyoto&region=Asia'), 'Hunza Valley')
        self.assertContains(self.client.get('/explore/', {'q': "' OR 1=1 --"}), 'No destinations match')

    def test_activity_edits_and_markup_escaping(self):
        self.data['title'] = '<img src=x onerror=alert(1)>'
        trip = self.create()
        self.assertContains(self.client.get(reverse('trip', args=[trip.pk])), '&lt;img')
        day = next(i for i, entry in enumerate(trip.itinerary) if entry['activities'])
        place = trip.itinerary[day]['activities'][0]['name']
        index = next(i for i, item in enumerate(CATALOG[trip.destination].places) if item[0] == place)
        url = reverse('mutate_trip', args=[trip.pk])
        self.assertEqual(self.client.post(url, {'action': 'remove', 'version': 1, 'day': day, 'activity': 0}).status_code, 302)
        self.assertEqual(self.client.post(url, {'action': 'add', 'version': 2, 'day': day, 'place': index}).status_code, 302)
        trip.refresh_from_db()
        self.assertIn(place, [a['name'] for a in trip.itinerary[day]['activities']])
        self.assertEqual(trip.version, 3)

    def test_invalid_mutations_preserve_version_and_revocation(self):
        trip = self.create()
        url = reverse('mutate_trip', args=[trip.pk])
        self.assertEqual(self.client.post(url, {'action': 'invite', 'version': 1, 'username': 'missing', 'permission': 'edit'}).status_code, 302)
        self.assertEqual(self.client.post(url, {'action': 'remove_collaborator', 'version': 1, 'user_id': 'invalid'}).status_code, 400)
        self.assertEqual(self.client.post(url, {'action': 'unknown', 'version': 1}).status_code, 400)
        self.assertEqual(self.client.post(url, {'action': 'restore', 'version': 1, 'restore_version': 'invalid'}).status_code, 400)
        trip.refresh_from_db()
        self.assertEqual(trip.version, 1)
        self.assertEqual(self.client.post(url, {'action': 'invite', 'version': 1, 'username': 'companion', 'permission': 'edit'}).status_code, 302)
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(url, {'action': 'note', 'version': 2, 'day': 0, 'note': 'Editor note'}).status_code, 302)
        self.client.force_login(self.owner)
        self.assertEqual(self.client.post(url, {'action': 'remove_collaborator', 'version': 3, 'user_id': self.other.pk}).status_code, 302)
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(url, {'action': 'note', 'version': 4, 'day': 0, 'note': 'Revoked'}).status_code, 404)
        self.client.force_login(self.owner)
        self.assertEqual(self.client.post(url, {'action': 'delete', 'version': 4}).status_code, 302)
        self.assertFalse(Trip.objects.exists())

    def test_invalid_dates_budgets_and_favorites(self):
        for changes, message in [
            ({'budget': 10}, 'Allow at least USD'),
            ({'start': timezone.localdate() - timedelta(days=1)}, 'Choose today or a future date'),
            ({'end': timezone.localdate() + timedelta(days=20)}, 'Choose a trip lasting 1 to 14 days'),
        ]:
            self.assertContains(self.client.post('/trips/new/', {**self.data, **changes}), message)
        self.assertFalse(Trip.objects.exists())
        self.assertEqual(self.client.post('/explore/kyoto/favorite/', {'action': 'invalid'}).status_code, 400)
        self.assertEqual(self.client.post('/explore/unknown/favorite/', {'action': 'add'}).status_code, 404)

    def test_rate_limit_database_failure_and_pruning(self):
        with patch('journeys.middleware.RateWindow.objects.get_or_create', side_effect=OperationalError('unavailable')):
            response = self.client.post('/trips/new/', self.data)
        self.assertEqual(response.status_code, 429)
        self.assertFalse(Trip.objects.exists())
        now = timezone.now()
        RateWindow.objects.create(key='old-test', count=1, expires=now - timedelta(minutes=1))
        RateWindow.objects.create(key='current-test', count=1, expires=now + timedelta(minutes=1))
        call_command('prune_rates', stdout=StringIO())
        self.assertFalse(RateWindow.objects.filter(key='old-test').exists())
        self.assertTrue(RateWindow.objects.filter(key='current-test').exists())


class PlannerConstraints(SimpleTestCase):
    def test_destinations_and_paces_respect_constraints(self):
        today = timezone.localdate()
        for destination in CATALOG:
            for pace in ('relaxed', 'regular', 'packed'):
                trip = Trip(destination=destination, start=today, end=today + timedelta(days=3),
                            travelers=2, budget=1500, interests='nature', pace=pace, accessibility=True)
                trip.itinerary = plan_trip(trip)
                self.assertEqual(len(trip.itinerary), 4)
                self.assertLessEqual(estimate(trip)['total'], trip.budget)
                selected = []
                lower_mobility = {item[0] for item in CATALOG[destination].places if item[6]}
                for day in trip.itinerary:
                    self.assertLessEqual(sum(a['minutes'] + a['transfer'] for a in day['activities']), 480)
                    for activity in day['activities']:
                        self.assertIn(activity['name'], lower_mobility)
                        selected.append(activity['name'])
                self.assertEqual(len(selected), len(set(selected)))


class ExternalAdapterTests(SimpleTestCase):
    @override_settings(DEBUG=False, RESEND_API_KEY='', RESEND_FROM_EMAIL='', CONTACT_INBOX='', RECAPTCHA_SITE_KEY='', RECAPTCHA_SECRET_KEY='')
    def test_missing_production_configuration_is_reported(self):
        self.assertEqual({warning.id for warning in provider_configuration(None)}, {'journeys.W001', 'journeys.W002'})

    @override_settings(DEBUG=False, RESEND_API_KEY='test-only', RESEND_FROM_EMAIL='sender@example.test', CONTACT_INBOX='contact@example.test', RECAPTCHA_SITE_KEY='test-only', RECAPTCHA_SECRET_KEY='test-only', RECAPTCHA_HOSTNAMES=('example.test',))
    def test_configured_production_adapter_check(self):
        self.assertEqual(provider_configuration(None), [])
    @override_settings(CAPTCHA_MODE='v2', RECAPTCHA_SITE_KEY='test-public-key', RECAPTCHA_SECRET_KEY='test-secret', RECAPTCHA_HOSTNAMES=('trailhatch.ahmershah.dev',))
    def test_google_v2_verification_without_live_credentials(self):
        request = RequestFactory().post('/login/', {'g-recaptcha-response': 'synthetic-token'})
        mocked = MagicMock()
        mocked.__enter__.return_value.read.return_value = json.dumps({'success': True, 'hostname': 'trailhatch.ahmershah.dev'}).encode()
        with patch('journeys.captcha.urllib.request.urlopen', return_value=mocked) as open_url:
            self.assertTrue(verify_captcha(request, 'login'))
            self.assertEqual(open_url.call_args.args[0].full_url, 'https://www.google.com/recaptcha/api/siteverify')
            mocked.__enter__.return_value.read.return_value = b'{"success":true,"hostname":"wrong.example"}'
            self.assertFalse(verify_captcha(request, 'login'))

    @override_settings(CAPTCHA_MODE='v3', RECAPTCHA_SITE_KEY='test-public-key', RECAPTCHA_SECRET_KEY='test-secret', RECAPTCHA_HOSTNAMES=('trailhatch.ahmershah.dev',), RECAPTCHA_MIN_SCORE=0.5)
    def test_google_v3_action_score_failure_and_honeypot(self):
        request = RequestFactory().post('/register/', {'g-recaptcha-response': 'synthetic-token'})
        response = MagicMock()
        def value(action, score):
            response.__enter__.return_value.read.return_value = json.dumps({'success': True, 'hostname': 'trailhatch.ahmershah.dev', 'action': action, 'score': score}).encode()
        with patch('journeys.captcha.urllib.request.urlopen', return_value=response):
            value('register', 0.9)
            self.assertTrue(verify_captcha(request, 'register'))
            value('login', 0.9)
            self.assertFalse(verify_captcha(request, 'register'))
            value('register', 0.1)
            self.assertFalse(verify_captcha(request, 'register'))
        with patch('journeys.captcha.urllib.request.urlopen', side_effect=TimeoutError):
            self.assertFalse(verify_captcha(request, 'register'))
        with patch('journeys.captcha.urllib.request.urlopen') as transport:
            bot = RequestFactory().post('/register/', {'website': 'spam', 'g-recaptcha-response': 'token'})
            self.assertFalse(verify_captcha(bot, 'register'))
            transport.assert_not_called()

    @override_settings(EMAIL_TRANSPORT='resend', RESEND_API_KEY='test-only-key', RESEND_FROM_EMAIL='Trailhatch <mail@example.test>')
    def test_resend_request_and_provider_error_without_live_credentials(self):
        response = MagicMock()
        response.__enter__.return_value.status = 200
        response.__enter__.return_value.read.return_value = b'{"id":"synthetic-id"}'
        with patch('journeys.email_service.urllib.request.urlopen', return_value=response) as transport:
            send_email(recipient='traveler@example.test', subject='Verification', text='Local test', idempotency_key='verify/test')
            request = transport.call_args.args[0]
            self.assertEqual(request.full_url, 'https://api.resend.com/emails')
            self.assertEqual(json.loads(request.data)['to'], ['traveler@example.test'])
            self.assertEqual(request.get_header('Idempotency-key'), 'verify/test')
        with patch('journeys.email_service.urllib.request.urlopen', side_effect=TimeoutError):
            with self.assertRaises(DeliveryError):
                send_email(recipient='traveler@example.test', subject='Verification', text='Local test', idempotency_key='verify/test')
