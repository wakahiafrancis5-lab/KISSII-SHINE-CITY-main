from django.db.models import Q
from django.urls import reverse

from apps.accounts.models import User
from .models import Notification


def managers():
    return User.objects.filter(Q(role=User.Role.MANAGER) | Q(is_superuser=True), is_active=True)


def notify(users, text, url, actor=None):
    """Tell each user once. The person who made the change is not told about it."""
    ids = {u.pk for u in users} - {actor.pk if actor else None}
    Notification.objects.bulk_create(
        Notification(recipient_id=pk, text=text[:200], url=url) for pk in sorted(ids))


def booking_url(user, booking):
    if user.pk == booking.customer_id:
        return reverse('bookings:mine')
    if user.role == User.Role.CLEANER and not user.is_superuser:
        return reverse('operations:jobs')
    return reverse('operations:booking', args=[booking.pk])


def notify_booking(users, booking, text, actor=None):
    for user in {u.pk: u for u in users}.values():
        notify([user], text, booking_url(user, booking), actor)
