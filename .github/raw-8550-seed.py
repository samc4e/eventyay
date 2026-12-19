"""Seed a local-only demo event for capturing the real organizer page."""
import json
import os
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.test import Client
from django.utils import timezone
from django_scopes import scope, scopes_disabled

from eventyay.base.models import Event, Organizer, SpeakerProfile, Team, User
from eventyay.base.models.settings import GlobalSettings

GlobalSettings().get_instance_identifier()
with scopes_disabled():
    user = User.objects.create_user(email='organizer@example.com', password=None, fullname='Demo Organizer', locale='en')
    organizer = Organizer.objects.create(name='Demo Conference', slug='demo')
    now = timezone.now()
    event = Event.objects.create(
        organizer=organizer, name='Demo Conference 2027', slug='conference',
        date_from=now + timedelta(days=30), date_to=now + timedelta(days=32),
        currency='USD', locale='en', is_public=True, live=True, email='info@example.com',
    )
    event.feature_flags['export_html_on_release'] = False
    event.save()
    team = Team.objects.create(
        name='Organizers', organizer=organizer, all_events=True,
        can_create_events=True, can_change_teams=True,
        can_change_organizer_settings=True, can_change_event_settings=True,
        can_change_submissions=True,
    )
    team.members.add(user)
    team.limit_events.add(event)
    with scope(event=event):
        for name in ('Alex Morgan', 'Jordan Lee', 'Taylor Reed', 'Casey Patel'):
            speaker = User.objects.create_user(
                email=name.lower().replace(' ', '.') + '@example.com', password=None,
                fullname=name, locale='en',
            )
            SpeakerProfile.objects.get_or_create(user=speaker, event=event, defaults={'has_arrived': name == 'Alex Morgan'})
    client = Client()
    client.force_login(user)
    (Path(os.environ['RUNNER_TEMP']) / 'session.json').write_text(json.dumps({
        'name': settings.SESSION_COOKIE_NAME,
        'value': client.cookies[settings.SESSION_COOKIE_NAME].value,
        'path': str(event.orga_urls.speakers),
    }))
