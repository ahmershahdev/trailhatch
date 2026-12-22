import json
import uuid
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlencode
from datetime import timedelta, date
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.models import User
from django.db import transaction, OperationalError, IntegrityError
from django.db.models import Q, F
from django.http import HttpResponse, Http404, JsonResponse
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST, require_GET
from django.utils.html import escape
from django.utils.http import url_has_allowed_host_and_scheme
from django.templatetags.static import static
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .catalog import CATALOG, DESTINATIONS, REGIONS
from .forms import RegisterForm, TripForm, ContactForm, VerificationForm, username_available, USERNAME_PATTERN
from .middleware import throttle
from .models import Trip, Revision, Collaborator, Favorite, EmailIdentity
from .planning import plan_trip, estimate, reschedule, add_activity, trip_snapshot, TRIP_FIELDS
from .captcha import captcha_context, verify_captcha
from .email_service import DeliveryError, email_configured, send_email
from .verification import issue_code, consume_code
from .public_content import POLICIES


@lru_cache(maxsize=1)
def photo_credits():
    path = Path(__file__).with_name('photo_credits.json')
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}


def page(request, template, title, description, *, crumbs=(), public=False, **context):
    canonical = settings.SITE_URL + request.path
    social_image = 'trailhatch/images/dolomites.webp'
    schema = [{"@context": "https://schema.org", "@type": "WebSite", "name": "Trailhatch", "url": settings.SITE_URL}]
    if crumbs:
        schema.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": settings.SITE_URL + url}
            for i, (name, url) in enumerate([("Home", "/"), *crumbs], 1)]})
    if public and "destination" in context:
        d = context["destination"]
        social_image = f'trailhatch/images/{d.image}.webp'
        schema.append({"@context": "https://schema.org", "@type": "TouristDestination", "name": d.name,
                       "description": d.description})
    return render(request, template, {"title": title, "description": description, "canonical": canonical,
        "crumbs": crumbs, "public": public, "social_image": social_image,
        "schema": json.dumps(schema, ensure_ascii=True).replace("<", "\\u003c"), **context})


def home(request):
    featured = [CATALOG[slug] for slug in ('kyoto', 'hunza', 'interlaken', 'lisbon', 'cape-town', 'queenstown')]
    return page(request, "home.html", "Travel well, wander further", "Discover 46 curated destinations and build thoughtful itineraries with Trailhatch.", public=True,
                destinations=featured, destination_count=len(DESTINATIONS), regions=REGIONS,
                stories=[CATALOG[slug] for slug in ('dolomites', 'istanbul', 'kyoto', 'cape-town', 'queenstown')])


def explore(request):
    query = request.GET.get("q", "").strip()[:100]
    region = request.GET.get("region", "")
    destinations = [d for d in DESTINATIONS if (not region or d.region == region)
                    and query.casefold() in f"{d.name} {d.country} {d.description}".casefold()]
    paginated = Paginator(destinations, 12).get_page(request.GET.get('page'))
    return page(request, "explore.html", "Explore destinations", "Explore curated destinations across the world, sample activities and estimated travel budgets.", public=True,
                crumbs=[("Explore", "/explore/")], destinations=paginated.object_list, query=query, region=region, regions=REGIONS,
                destination_count=len(DESTINATIONS), page_obj=paginated, pagination_query=urlencode({'q': query, 'region': region}))


def destination(request, slug):
    d = CATALOG.get(slug)
    if not d:
        raise Http404
    favorite = request.user.is_authenticated and Favorite.objects.filter(user=request.user, destination=slug).exists()
    related = [item for item in DESTINATIONS if item.region == d.region and item.slug != slug][:3]
    return page(request, "destination.html", d.name, d.description, public=True, destination=d, favorite=favorite, related=related, photo_credit=photo_credits().get(slug),
                crumbs=[("Explore", "/explore/"), (d.name, request.path)])


@login_required
@require_POST
def favorite(request, slug):
    if slug not in CATALOG:
        raise Http404
    if limited := throttle(request, "favorite", 30):
        return limited
    action = request.POST.get('action')
    if action == "remove":
        Favorite.objects.filter(user=request.user, destination=slug).delete()
    elif action == 'add':
        Favorite.objects.get_or_create(user=request.user, destination=slug)
    else:
        return HttpResponse('Invalid favorite action.', status=400)
    return redirect("destination", slug=slug)


def auth_page(request, register=False):
    if request.user.is_authenticated:
        return redirect("trips")
    form = RegisterForm(request.POST or None) if register else AuthenticationForm(request, data=request.POST or None)
    next_url = request.POST.get('next') or request.GET.get('next') or ''
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        next_url = ''
    if not register:
        form.fields['username'].widget.attrs['placeholder'] = 'Your username'
        form.fields['password'].widget.attrs['placeholder'] = 'Enter your password'
    action = 'register' if register else 'login'
    if request.method == "POST":
        if limited := throttle(request, 'register' if register else 'auth', 20 if register else 8, 300):
            return limited
        if not verify_captcha(request, action):
            form.add_error(None, 'Complete the security check and try again.')
        elif form.is_valid():
            if not register:
                login(request, form.get_user())
                return redirect(next_url or 'trips')
            if not email_configured():
                form.add_error(None, 'Email verification is temporarily unavailable.')
            else:
                try:
                    with transaction.atomic():
                        user = form.save(commit=False)
                        user.is_active = False
                        user.save()
                        identity = EmailIdentity.objects.create(user=user, email=form.cleaned_data['email'])
                except IntegrityError:
                    form.add_error(None, 'This username or email is already in use.')
                except OperationalError:
                    form.add_error(None, 'Registration is temporarily unavailable. Please try again.')
                else:
                    request.session['pending_verification'] = {'user': user.pk, 'next': next_url}
                    try:
                        issue_code(identity)
                        messages.success(request, 'Check your email for your six-digit verification code.')
                    except (DeliveryError, OperationalError):
                        messages.error(request, 'We could not send the code. Try resending it shortly.')
                    return redirect('verify_email')
        elif not register:
            username = request.POST.get('username', '')[:150]
            pending = User.objects.filter(username__iexact=username, is_active=False, email_identity__verified_at__isnull=True, email_identity__isnull=False).first()
            if pending and pending.check_password(request.POST.get('password', '')):
                request.session['pending_verification'] = {'user': pending.pk, 'next': next_url}
                return redirect('verify_email')
    title = "Create your account" if register else "Welcome back"
    return page(request, "auth.html", title, "Access your travel plans.", form=form, register=register, next_url=next_url,
                **captcha_context(request, action))


@require_GET
def username_check(request):
    if limited := throttle(request, 'username-check', 80, 60):
        return limited
    value = request.GET.get('username', '').strip().lower()[:33]
    valid = bool(USERNAME_PATTERN.fullmatch(value))
    return JsonResponse({'valid': valid, 'available': valid and username_available(value)})


def verify_email(request):
    if request.user.is_authenticated:
        return redirect('trips')
    pending = request.session.get('pending_verification', {})
    identity = EmailIdentity.objects.select_related('user').filter(user_id=pending.get('user'), verified_at__isnull=True).first()
    if not identity:
        return redirect('login')
    form = VerificationForm(request.POST or None)
    if request.method == 'POST':
        if limited := throttle(request, 'verify-email', 15, 300):
            return limited
        if not verify_captcha(request, 'verify_email'):
            messages.error(request, 'Complete the security check and try again.')
        elif request.POST.get('action') == 'resend':
            if limited := throttle(request, 'resend-email', 4, 600):
                return limited
            try:
                if issue_code(identity):
                    messages.success(request, 'A new code has been sent. Only the latest code works.')
                else:
                    messages.error(request, 'Wait at least one minute before requesting another code.')
            except (DeliveryError, OperationalError):
                messages.error(request, 'Email delivery is temporarily unavailable.')
            return redirect('verify_email')
        elif form.is_valid():
            try:
                verified = consume_code(identity, form.cleaned_data['code'])
            except OperationalError:
                messages.error(request, 'Verification is temporarily unavailable. Please try again.')
                return redirect('verify_email')
            if verified:
                next_url = pending.get('next') or 'trips'
                request.session.pop('pending_verification', None)
                login(request, identity.user, backend='django.contrib.auth.backends.ModelBackend')
                messages.success(request, 'Your email is verified. Your journey starts here.')
                return redirect(next_url)
            form.add_error('code', 'That code is incorrect, expired or already used. Request a new code if necessary.')
    return page(request, 'verify.html', 'Verify your email', 'Enter your one-time email verification code.', form=form, email=identity.email,
                local_mail=settings.EMAIL_TRANSPORT == 'local' and settings.DEBUG, **captcha_context(request, 'verify_email'))


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == 'POST':
        if limited := throttle(request, 'contact', 5, 600):
            return limited
        if not verify_captcha(request, 'contact'):
            form.add_error(None, 'Complete the security check and try again.')
        elif form.is_valid():
            data = form.cleaned_data
            try:
                if not settings.CONTACT_INBOX:
                    raise DeliveryError('No support inbox configured.')
                send_email(recipient=settings.CONTACT_INBOX, subject=f'Trailhatch contact: {data["subject"]}',
                           text=f'Name: {data["name"]}\nEmail: {data["email"]}\n\n{data["message"]}',
                           reply_to=data['email'], idempotency_key=f'contact/{uuid.uuid4()}')
                messages.success(request, 'Your message was received. Thank you for getting in touch.')
                return redirect('contact')
            except DeliveryError:
                form.add_error(None, 'We could not deliver your message right now. Please try again later.')
    return page(request, 'contact.html', 'Contact Trailhatch', 'Get help with your account, itinerary or privacy request.', public=True,
                crumbs=[('Contact', '/contact/')], form=form, **captcha_context(request, 'contact'))


def about(request):
    return page(request, 'about.html', 'About Trailhatch', 'A thoughtful approach to independent travel planning and personalized itineraries.', public=True,
                crumbs=[('About', '/about/')], destination_count=len(DESTINATIONS), region_count=len(REGIONS))


def policy(request, kind):
    content = POLICIES.get(kind)
    if not content:
        raise Http404
    return page(request, 'policy.html', content['title'], content['intro'], public=True, content=content,
                crumbs=[(content['title'], request.path)])


def credits(request):
    photos = photo_credits()
    entries = [(destination, photos[destination.slug]) for destination in DESTINATIONS if destination.slug in photos]
    return page(request, 'credits.html', 'Photography and credits', 'Source and license details for destination imagery used by Trailhatch.',
                public=True, crumbs=[('Photography credits', '/credits/')], entries=entries)


def visible_trips(user):
    return Trip.objects.filter(Q(owner=user) | Q(collaborators__user=user)).distinct()


@login_required
def account(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    for name, placeholder in [('old_password', 'Current password'), ('new_password1', 'Create a strong password'), ('new_password2', 'Confirm your new password')]:
        form.fields[name].widget.attrs['placeholder'] = placeholder
    if request.method == 'POST':
        if limited := throttle(request, 'password-change', 8, 300):
            return limited
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was updated.')
            return redirect('account')
    return page(request, 'account.html', 'Your account', 'Manage your Trailhatch account.', form=form, identity=EmailIdentity.objects.filter(user=request.user).first(),
                crumbs=[('Account', '/account/')])


@login_required
def trips(request):
    favorites = [CATALOG[slug] for slug in Favorite.objects.filter(user=request.user).values_list("destination", flat=True) if slug in CATALOG]
    trip_list = list(visible_trips(request.user))
    trip_cards = [{'trip': trip, 'destination': CATALOG[trip.destination]} for trip in trip_list if trip.destination in CATALOG]
    return page(request, "trips.html", "Your trips", "Manage your travel plans.", trips=trip_list, trip_cards=trip_cards,
                favorites=favorites, crumbs=[("My trips", "/trips/")])


@login_required
def create_trip(request):
    initial = {"request_id": uuid.uuid4(), "start": timezone.localdate() + timedelta(days=7), "end": timezone.localdate() + timedelta(days=9),
               "destination": request.GET.get("destination", "dolomites"), "budget": 600, "travelers": 1, "pace": "regular", "interests": "balanced"}
    form = TripForm(request.POST or None, initial=initial)
    if request.method == "POST":
        if limited := throttle(request, "create-trip", 10):
            return limited
        if form.is_valid():
            trip = form.save(commit=False)
            trip.pk = form.cleaned_data["request_id"]
            trip.owner = request.user
            trip.itinerary = plan_trip(trip)
            try:
                with transaction.atomic():
                    trip.save(force_insert=True)
                    Revision.objects.create(trip=trip, version=trip.version, itinerary=trip.itinerary, details=trip_snapshot(trip))
            except (IntegrityError, OperationalError):
                if not Trip.objects.filter(pk=trip.pk, owner=request.user).exists():
                    return HttpResponse("Unable to save this trip. Please retry.", status=409)
            return redirect("trip", pk=trip.pk)
    return page(request, "planner.html", "Plan your trip", "Create a personalized travel itinerary.", form=form,
                rates=json.dumps({d.slug: d.daily for d in DESTINATIONS}),
                crumbs=[("My trips", "/trips/"), ("New trip", request.path)])


def trip_context(trip):
    activities = [item for day in trip.itinerary for item in day['activities']]
    selected = {item['name'] for item in activities}
    available_places = [(i, p[0]) for i, p in enumerate(CATALOG[trip.destination].places)
                        if p[0] not in selected and (not trip.accessibility or p[6])]
    days = [{**day, 'display_date': date.fromisoformat(day['date'])} for day in trip.itinerary]
    matched = sum(trip.interests == 'balanced' or a['category'] == trip.interests for a in activities)
    return {"trip": trip, "destination": CATALOG[trip.destination], "budget": estimate(trip),
            "available_places": available_places, 'days': days, 'activity_count': len(activities), 'matched': matched}


@login_required
def trip_detail(request, pk):
    trip = get_object_or_404(visible_trips(request.user), pk=pk)
    owner = trip.owner_id == request.user.id
    editable = owner or trip.collaborators.filter(user=request.user, can_edit=True).exists()
    return page(request, "trip.html", trip.title, "Your travel itinerary and budget.", **trip_context(trip),
                editable=editable, owner=owner, revisions=trip.revisions.all()[:20], collaborators=trip.collaborators.select_related("user"),
                crumbs=[("My trips", "/trips/"), (trip.title, request.path)])


@login_required
def edit_details(request, pk):
    trip = get_object_or_404(Trip, pk=pk, owner=request.user)
    form = TripForm(request.POST or None, instance=trip, initial={'request_id': trip.pk})
    version = trip.version
    if request.method == 'POST':
        if limited := throttle(request, 'edit-trip', 30):
            return limited
        try:
            version = int(request.POST.get('version', ''))
        except ValueError:
            return HttpResponse('Invalid revision.', status=400)
        if form.is_valid():
            updated = form.save(commit=False)
            changes = {field: getattr(updated, field) for field in TRIP_FIELDS}
            changes['itinerary'] = plan_trip(updated)
            try:
                with transaction.atomic():
                    if not Trip.objects.filter(pk=pk, owner=request.user, version=version).update(**changes, version=F('version') + 1, updated=timezone.now()):
                        return HttpResponse('This trip changed. Reload before editing.', status=409)
                    Revision.objects.create(trip=trip, version=version + 1, itinerary=changes['itinerary'], details=trip_snapshot(updated))
            except OperationalError:
                return HttpResponse('The trip is busy. Reload and try again.', status=409)
            return redirect('trip', pk=pk)
    return page(request, 'planner.html', 'Edit trip details', 'Update travel dates, preferences and budget.',
                form=form, editing=True, version=version, rates=json.dumps({d.slug: d.daily for d in DESTINATIONS}),
                crumbs=[('My trips', '/trips/'), (trip.title, reverse('trip', args=[pk])), ('Edit details', request.path)])


@login_required
@require_POST
def mutate_trip(request, pk):
    if limited := throttle(request, "edit-trip", 30):
        return limited
    trip = get_object_or_404(visible_trips(request.user), pk=pk)
    owner = trip.owner_id == request.user.id
    if not owner and not trip.collaborators.filter(user=request.user, can_edit=True).exists():
        raise Http404
    action = request.POST.get("action")
    try:
        version = int(request.POST.get("version", ""))
    except ValueError:
        return HttpResponse("Invalid revision.", status=400)
    if version != trip.version:
        return HttpResponse("This trip changed in another session. Reload before editing.", status=409)
    changes = {}
    itinerary_changed = False
    if action == "regenerate":
        changes["itinerary"] = plan_trip(trip)
        itinerary_changed = True
    elif action in {"note", "remove", "add"}:
        try:
            index = int(request.POST.get("day", ""))
            if not 0 <= index < len(trip.itinerary):
                raise ValueError
            day = trip.itinerary[index]
            if action == "note":
                note = request.POST.get("note", "")
                if len(note) > 500:
                    raise ValueError
                day["note"] = note
            elif action == "remove":
                activity = int(request.POST.get("activity", ""))
                if not 0 <= activity < len(day["activities"]):
                    raise ValueError
                del day["activities"][activity]
                reschedule(day["activities"])
            else:
                add_activity(trip, day, int(request.POST.get("place", "")))
            changes["itinerary"] = trip.itinerary
            itinerary_changed = True
        except (ValueError, IndexError):
            messages.error(request, "That activity or change does not fit the itinerary. Check your budget and schedule.")
            return redirect("trip", pk=pk)
    elif action == "restore":
        try:
            restore_version = int(request.POST.get("restore_version", ""))
        except ValueError:
            return HttpResponse("Invalid revision.", status=400)
        revision = get_object_or_404(trip.revisions, version=restore_version)
        if revision.details and revision.details != trip_snapshot(trip):
            if not owner:
                return HttpResponse('Only the trip owner can restore earlier trip details.', status=403)
            changes.update(revision.details)
            for field in ('start', 'end'):
                changes[field] = date.fromisoformat(changes[field])
        changes["itinerary"] = revision.itinerary
        itinerary_changed = True
    elif owner and action in {"publish", "revoke"}:
        changes["share_token"] = uuid.uuid4() if action == "publish" else None
    elif owner and action == 'invite':
        collaborator = User.objects.filter(username=request.POST.get('username', '')[:150], is_active=True).exclude(pk=request.user.pk).first()
        permission = request.POST.get('permission')
        if not collaborator or permission not in {'view', 'edit'}:
            messages.error(request, 'Choose a registered traveler and a valid permission.')
            return redirect('trip', pk=pk)
    elif owner and action == 'remove_collaborator':
        try:
            collaborator_id = int(request.POST.get('user_id', ''))
            if collaborator_id < 1:
                raise ValueError
        except ValueError:
            return HttpResponse('Invalid collaborator.', status=400)
    elif owner and action == 'delete':
        pass
    else:
        return HttpResponse("Invalid action.", status=400)
    try:
        with transaction.atomic():
            allowed = Trip.objects.filter(pk=pk, version=version)
            # Permission changes increment the same version under this write lock.
            # Keep the conditional SQL update on the trip table for MySQL atomicity.
            if not allowed.update(**changes, version=F("version") + 1, updated=timezone.now()):
                return HttpResponse("This trip changed in another session. Reload before editing.", status=409)
            if action == "delete":
                Trip.objects.filter(pk=pk).delete()
                return redirect("trips")
            if action == "invite":
                Collaborator.objects.update_or_create(trip=trip, user=collaborator, defaults={'can_edit': permission == 'edit'})
            elif action == "remove_collaborator":
                Collaborator.objects.filter(trip=trip, user_id=collaborator_id).delete()
            if itinerary_changed:
                for field in TRIP_FIELDS:
                    if field in changes:
                        setattr(trip, field, changes[field])
                Revision.objects.create(trip=trip, version=version + 1, itinerary=changes["itinerary"], details=trip_snapshot(trip))
    except OperationalError:
        return HttpResponse("The trip is busy. Reload and try again.", status=409)
    return redirect("trip", pk=pk)


def shared(request, token):
    trip = get_object_or_404(Trip, share_token=token)
    return page(request, "trip.html", trip.title, "Shared travel itinerary.", **trip_context(trip), editable=False, owner=False)


@login_required
def export(request, pk, format):
    trip = get_object_or_404(visible_trips(request.user), pk=pk)
    if limited := throttle(request, "export", 12):
        return limited
    if format == "ics":
        from .exports import calendar
        response = HttpResponse(calendar(trip), content_type="text/calendar; charset=utf-8")
    elif format == "pdf":
        from .exports import pdf
        response = HttpResponse(pdf(trip), content_type="application/pdf")
    else:
        raise Http404
    response["Content-Disposition"] = f'attachment; filename="trailhatch-{trip.pk}.{format}"'
    response["Cache-Control"] = "private, no-store"
    return response


@api_view(["GET"])
def api_trips(request):
    if limited := throttle(request, 'api-read', 120):
        return limited
    return Response([{"id": str(t.pk), "title": t.title, "destination": t.destination, "version": t.version,
                      "start": t.start, "end": t.end} for t in visible_trips(request.user)])


@api_view(["GET"])
def api_trip(request, pk):
    if limited := throttle(request, 'api-read', 120):
        return limited
    trip = get_object_or_404(visible_trips(request.user), pk=pk)
    return Response({"id": str(trip.pk), "title": trip.title, "version": trip.version, "itinerary": trip.itinerary, "budget": estimate(trip)})


def seo_file(request, name):
    if name == "robots.txt":
        text = f"User-agent: *\nAllow: /\nDisallow: /trips/\nDisallow: /share/\nDisallow: /api/\nDisallow: /account/\nDisallow: /admin/\nDisallow: /login/\nDisallow: /register/\nDisallow: /verify/\nSitemap: {settings.SITE_URL}/sitemap.xml\n"
    elif name == "sitemap.xml":
        paths = ["/", "/explore/", "/about/", "/contact/", "/privacy-policy/", "/terms-of-service/", "/refund-policy/", "/credits/"] + [reverse("destination", args=[d.slug]) for d in DESTINATIONS]
        text = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{escape(settings.SITE_URL + path)}</loc></url>" for path in paths) + "</urlset>"
        response = HttpResponse(text, content_type="application/xml")
        response['Cache-Control'] = 'public, max-age=300'
        return response
    elif name in {"llms.txt", "llms-full.txt"}:
        text = "# Trailhatch\n\n> Personalized travel itinerary and budget planning.\n\n"
        text += f"- [Home]({settings.SITE_URL}/): Travel planning and itinerary tools.\n- [Explore]({settings.SITE_URL}/explore/): Curated destinations and experiences.\n"
        for label, path in [('About', '/about/'), ('Contact', '/contact/'), ('Privacy policy', '/privacy-policy/'), ('Terms of service', '/terms-of-service/'), ('Refund policy', '/refund-policy/'), ('Photography credits', '/credits/')]:
            text += f'- [{label}]({settings.SITE_URL}{path})\n'
        if name == 'llms-full.txt':
            text += '\nTravelers can create an account, select dates and party size, set a USD budget and activity preferences, generate and edit an itinerary, save places, invite collaborators and export a PDF or calendar. Route suggestions use an illustrative catalogue and trained synthetic preference ranking.\n\n## Destinations\n\n'
        for d in DESTINATIONS:
            text += f"- [{d.name}]({settings.SITE_URL}/explore/{d.slug}/): {d.description}\n"
            if name == "llms-full.txt":
                text += f'  - Country: {d.country}. Region: {d.region}. Estimated daily expense per traveler: USD {d.daily}. Illustrative temperature range: {d.temperature}.\n'
                text += "".join(f"  - {p[0]} ({p[1]}), estimated USD {p[2]} per traveler, {p[3]} minutes.\n" for p in d.places)
        text += "\nCatalogue costs, weather ranges and schedules are illustrative estimates. Private trips require authorization.\n"
    else:
        raise Http404
    response = HttpResponse(text, content_type="text/plain; charset=utf-8")
    response["Cache-Control"] = "public, max-age=300"
    return response


def favicon(request):
    response = redirect(static('trailhatch/favicon.ico'))
    response['Cache-Control'] = 'public, max-age=300'
    return response


def error404(request, exception):
    return render(request, "error.html", {"title": "Page not found", "code": "404", "description": "This trail ends here."}, status=404)


def error403(request, exception=None, reason=None):
    return render(request, 'error.html', {'title': 'Access denied', 'code': '403', 'description': 'Your request could not be verified. Return home and try again.'}, status=403)


def error500(request):
    return render(request, 'error.html', {'title': 'Something went wrong', 'code': '500', 'description': 'We could not load this page. Please try again shortly.'}, status=500)
