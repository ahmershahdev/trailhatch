from django.db import models
from django.conf import settings
from django.db.models import Q
import uuid


class Trip(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="trips")
    title = models.CharField(max_length=100)
    destination = models.CharField(max_length=40)
    start = models.DateField()
    end = models.DateField()
    travelers = models.PositiveSmallIntegerField(default=1)
    budget = models.PositiveIntegerField()
    interests = models.CharField(max_length=30, default="balanced")
    pace = models.CharField(max_length=20, default="regular")
    accessibility = models.BooleanField(default=False)
    itinerary = models.JSONField(default=list)
    version = models.PositiveIntegerField(default=1)
    share_token = models.UUIDField(null=True, unique=True, editable=False)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated"]
        constraints = [
            models.CheckConstraint(condition=Q(end__gte=models.F("start")), name="trip_valid_dates"),
            models.CheckConstraint(condition=Q(travelers__gte=1, travelers__lte=12), name="trip_valid_travelers"),
            models.CheckConstraint(condition=Q(budget__gte=1), name="trip_positive_budget"),
        ]


class Revision(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="revisions")
    version = models.PositiveIntegerField()
    itinerary = models.JSONField()
    details = models.JSONField(default=dict)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["trip", "version"], name="unique_trip_revision")]
        ordering = ["-version"]


class Collaborator(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="collaborators")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    can_edit = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["trip", "user"], name="unique_trip_collaborator")]


class RateWindow(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    count = models.PositiveIntegerField(default=0)
    expires = models.DateTimeField(db_index=True)


class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    destination = models.CharField(max_length=40)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "destination"], name="unique_favorite")]


class EmailIdentity(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='email_identity')
    email = models.EmailField(unique=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    generation = models.UUIDField(default=uuid.uuid4, editable=False)
    code_digest = models.CharField(max_length=64, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    last_sent_at = models.DateTimeField(null=True, blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
