from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone
import re
from .catalog import CATALOG, INTERESTS
from .models import Trip, EmailIdentity


USERNAME_PATTERN = re.compile(r'^[a-z0-9][a-z0-9._-]{2,31}$')


def username_available(value):
    return bool(USERNAME_PATTERN.fullmatch(value) and not User.objects.filter(username__iexact=value).exists())


class RegisterForm(UserCreationForm):
    username = forms.CharField(max_length=32, widget=forms.TextInput(attrs={'placeholder': 'e.g. alex.wanders', 'autocomplete': 'username', 'data-username-check': ''}), help_text='3–32 characters, using letters, numbers, dots, hyphens or underscores.')
    email = forms.EmailField(max_length=254, widget=forms.EmailInput(attrs={'placeholder': 'you@example.com', 'autocomplete': 'email'}))

    class Meta:
        model = User
        fields = ('username', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs['placeholder'] = 'Create a strong password'
        self.fields['password2'].widget.attrs['placeholder'] = 'Enter your password again'

    def clean_username(self):
        username = self.cleaned_data['username'].strip().lower()
        if not USERNAME_PATTERN.fullmatch(username):
            raise forms.ValidationError('Choose 3–32 letters, numbers, dots, hyphens or underscores.')
        if not username_available(username):
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if EmailIdentity.objects.filter(email=email).exists() or User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('We could not create an account with this email. Sign in or continue verification if you already registered.')
        return email


class VerificationForm(forms.Form):
    code = forms.CharField(min_length=6, max_length=6, widget=forms.TextInput(attrs={'placeholder': '000000', 'inputmode': 'numeric', 'autocomplete': 'one-time-code', 'pattern': '[0-9]{6}'}))

    def clean_code(self):
        code = self.cleaned_data['code']
        if not code.isascii() or not code.isdigit():
            raise forms.ValidationError('Enter the six-digit code.')
        return code


class ContactForm(forms.Form):
    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'placeholder': 'Your full name', 'autocomplete': 'name'}))
    email = forms.EmailField(max_length=254, widget=forms.EmailInput(attrs={'placeholder': 'you@example.com', 'autocomplete': 'email'}))
    subject = forms.ChoiceField(choices=[('', 'Select a topic'), ('planning', 'Trip planning help'), ('account', 'Account and verification'), ('privacy', 'Privacy or data request'), ('feedback', 'Feedback or partnership')])
    message = forms.CharField(min_length=10, max_length=2000, widget=forms.Textarea(attrs={'placeholder': 'How can we help with your Trailhatch journey?', 'rows': 5}))


class TripForm(forms.ModelForm):
    request_id = forms.UUIDField(widget=forms.HiddenInput)
    destination = forms.ChoiceField(choices=[(d.slug, f"{d.name}, {d.country}") for d in CATALOG.values()])
    interests = forms.ChoiceField(choices=INTERESTS)
    pace = forms.ChoiceField(choices=[("relaxed", "Slow & easy"), ("regular", "Well paced"), ("packed", "See more")])
    budget = forms.IntegerField(min_value=1, max_value=1000000, label="Total budget (USD)")
    travelers = forms.IntegerField(min_value=1, max_value=12)
    start = forms.DateField(widget=forms.DateInput(format='%Y-%m-%d', attrs={"type": "date"}), label="Departure")
    end = forms.DateField(widget=forms.DateInput(format='%Y-%m-%d', attrs={"type": "date"}), label="Return")
    accessibility = forms.BooleanField(required=False, label="Prefer lower-mobility activities")

    class Meta:
        model = Trip
        fields = ["title", "destination", "start", "end", "travelers", "budget", "interests", "pace", "accessibility", "request_id"]
        widgets = {"title": forms.TextInput(attrs={"placeholder": "e.g. A week in the mountains"})}

    def clean(self):
        data = super().clean()
        start, end = data.get("start"), data.get("end")
        if start and end:
            if start < timezone.localdate():
                self.add_error("start", "Choose today or a future date.")
            if not 0 <= (end - start).days < 14:
                self.add_error("end", "Choose a trip lasting 1 to 14 days.")
            elif data.get('destination') and data.get('travelers') and data.get('budget'):
                minimum = CATALOG[data['destination']].daily * data['travelers'] * ((end - start).days + 1)
                if data['budget'] < minimum:
                    self.add_error('budget', f'Allow at least USD {minimum} for estimated daily expenses.')
        return data
