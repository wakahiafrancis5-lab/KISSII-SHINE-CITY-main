"""Slows password guessing on both the site login and Django admin.

Counts live in Django's cache (memory by default), so they reset when the server restarts
and are per process. Use a shared cache if more than one process is run.
"""
from hashlib import sha256

from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.forms import AuthenticationForm
from django.core.cache import cache
from django.core.exceptions import PermissionDenied

MAX_TRIES = 5
WAIT_SECONDS = 15 * 60


class ThrottledBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        address = request.META.get('REMOTE_ADDR', '') if request else ''
        key = 'login:' + sha256(f'{address}|{username.lower()}'.encode()).hexdigest()
        if cache.get(key, 0) >= MAX_TRIES:
            raise PermissionDenied
        user = super().authenticate(request, username=username, password=password, **kwargs)
        if user:
            cache.delete(key)
        else:
            cache.add(key, 0, WAIT_SECONDS)
            cache.incr(key)
        return user


class LoginForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        'invalid_login': 'Login failed. Check your username and password. '
                         'After 5 wrong tries, wait 15 minutes.',
    }
