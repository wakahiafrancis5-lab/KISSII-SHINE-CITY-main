from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.bookings.models import Booking
from .models import Invoice, Payment


def invoice_for(booking):
    """Return the booking's invoice, raising it once the booking is confirmed."""
    invoice = Invoice.objects.filter(booking=booking).first()
    if invoice or booking.status not in Invoice.BILLABLE:
        return invoice
    return Invoice.objects.get_or_create(booking=booking, defaults={'amount': booking.total})[0]


def _lock_payable(invoice):
    Booking.objects.select_for_update().get(pk=invoice.booking_id)
    invoice = Invoice.objects.select_for_update().get(pk=invoice.pk)
    if not invoice.payable:
        raise ValidationError('This invoice cannot be paid: it is already paid or the booking is cancelled.')
    return invoice


@transaction.atomic
def start_mpesa(invoice, phone):
    invoice = _lock_payable(invoice)
    invoice.payments.filter(status='pending').update(status='failed')
    return invoice.payments.create(method='mpesa_test', amount=invoice.amount, phone=phone)


@transaction.atomic
def finish_mpesa(payment, approved):
    invoice = _lock_payable(payment.invoice)
    changes = {'status': 'paid', 'paid_at': timezone.now()} if approved else {'status': 'failed'}
    current = Payment.objects.select_for_update().filter(pk=payment.pk, invoice=invoice, status='pending').first()
    if not current:
        raise ValidationError('This payment request has expired.')
    for field, value in changes.items():
        setattr(current, field, value)
    current.save(update_fields=list(changes))


@transaction.atomic
def record_cash(invoice, actor=None):
    invoice = _lock_payable(invoice)
    invoice.payments.filter(status='pending').update(status='failed')
    payment = Payment(invoice=invoice, method='cash', amount=invoice.amount, status='paid', paid_at=timezone.now())
    payment.actor = actor
    payment.save()
    return payment
