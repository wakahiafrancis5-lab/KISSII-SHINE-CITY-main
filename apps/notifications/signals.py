"""Turns saved changes into notifications, so the website and Django admin behave the same.

Views set `instance.actor` so people are not told about their own actions.
Changes made with QuerySet.update() send no signals, so status changes must use save().
"""
from django.db.models.signals import m2m_changed, post_save, pre_save
from django.dispatch import receiver
from django.urls import reverse

from apps.billing.models import Payment
from apps.bookings.models import Booking
from apps.core.models import ContactMessage
from apps.quotations.models import Quotation
from .services import managers, notify, notify_booking


@receiver(pre_save, sender=Booking)
@receiver(pre_save, sender=Quotation)
@receiver(pre_save, sender=Payment)
def remember_old(sender, instance, **kwargs):
    fields = {Booking: ['status', 'date', 'slot', 'address'], Quotation: ['status', 'amount']}.get(sender, ['status'])
    instance._old = sender.objects.filter(pk=instance.pk).values(*fields).first() if instance.pk else None


@receiver(post_save, sender=Booking)
def booking_saved(sender, instance, created, raw=False, **kwargs):
    if raw:
        return
    actor = getattr(instance, 'actor', None)
    name = f'Booking #{instance.pk} ({instance.service.name})'
    if created:
        notify_booking(managers(), instance, f'New {name} for {instance.date:%d %b}.', actor)
    elif instance._old and instance._old['status'] != instance.status:
        people = [instance.customer, *managers(), *instance.cleaners.all()]
        notify_booking(people, instance, f'{name} is now {instance.get_status_display().lower()}.', actor)
    if not created and instance._old and any(
            instance._old[f] != getattr(instance, f) for f in ('date', 'slot', 'address')):
        people = [instance.customer, *managers(), *instance.cleaners.all()]
        notify_booking(people, instance, f'{name} details changed: {instance.date:%d %b}, '
                       f'{instance.get_slot_display().lower()}. Please check.', actor)


@receiver(m2m_changed, sender=Booking.cleaners.through)
def team_changed(sender, instance, action, reverse, pk_set, **kwargs):
    if reverse or action not in ('post_add', 'post_remove') or not pk_set:
        return
    users = instance.cleaners.model.objects.filter(pk__in=pk_set)
    word = 'assigned to' if action == 'post_add' else 'removed from'
    notify_booking(users, instance, f'You were {word} booking #{instance.pk} on {instance.date:%d %b}.',
                   getattr(instance, 'actor', None))
    if action == 'post_add':
        notify_booking([instance.customer], instance,
                       f'A cleaning team has been assigned to booking #{instance.pk}.',
                       getattr(instance, 'actor', None))


@receiver(post_save, sender=Quotation)
def quotation_saved(sender, instance, created, raw=False, **kwargs):
    if raw:
        return
    actor = getattr(instance, 'actor', None)
    name = f'price request #{instance.pk} ({instance.service.name})'
    old = instance._old or {}
    staff_url = reverse('operations:quotes')
    if created:
        notify(managers(), f'New request: {name}.', staff_url, actor)
    elif instance.status == 'sent' and (old.get('status') != 'sent' or old.get('amount') != instance.amount):
        notify([instance.customer], f'Your price for {name} is KSh {instance.amount:,.0f}.',
               reverse('bookings:mine'), actor)
    elif instance.status in ('accepted', 'declined') and old.get('status') != instance.status:
        notify(managers(), f'The customer {instance.status} {name}.', staff_url, actor)


@receiver(post_save, sender=Payment)
def payment_saved(sender, instance, raw=False, **kwargs):
    if raw or instance.status != 'paid' or (instance._old or {}).get('status') == 'paid':
        return
    booking = instance.invoice.booking
    url = reverse('billing:invoice', args=[booking.pk])
    test = ' (test, no money moved)' if instance.method == 'mpesa_test' else ''
    notify([booking.customer, *managers()],
           f'Payment of KSh {instance.amount:,.0f} recorded for booking #{booking.pk}{test}.',
           url, getattr(instance, 'actor', None))


@receiver(post_save, sender=ContactMessage)
def message_saved(sender, instance, created, raw=False, **kwargs):
    if created and not raw:
        notify(managers(), f'New message from {instance.name}.', reverse('operations:inbox'))
