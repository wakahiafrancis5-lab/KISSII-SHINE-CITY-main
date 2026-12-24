from datetime import timedelta

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.bookings.models import Booking
from apps.services.models import Service
from .models import Invoice, Payment


@override_settings(MPESA_SIMULATE=True)
class BillingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('amina', password='x-Long-pass-91')
        self.manager = User.objects.create_user('boss', password='x-Long-pass-91', role=User.Role.MANAGER)
        self.booking = Booking.objects.create(
            customer=self.user, service=Service.objects.get(slug='sofa'), total=1500, status='confirmed',
            date=timezone.localdate() + timedelta(days=2), slot='morning', address='Kisii <b>')
        self.client.force_login(self.user)

    def url(self, name, pk=None):
        return reverse(f'billing:{name}', args=[pk or self.booking.pk])

    def pay(self, decision='approve'):
        self.client.post(self.url('invoice'), {'phone': '0712 345 678'})
        payment = Payment.objects.first()
        self.client.post(self.url('prompt', payment.pk), {'decision': decision})
        payment.refresh_from_db()
        return payment

    def test_pay_and_download(self):
        self.assertEqual(self.client.get(self.url('receipt_pdf')).status_code, 404)
        payment = self.pay()
        self.assertEqual((payment.status, payment.amount, payment.phone), ('paid', 1500, '254712345678'))
        for name in ('invoice_pdf', 'receipt_pdf'):
            self.assertTrue(self.client.get(self.url(name)).content.startswith(b'%PDF'))
        self.client.post(self.url('invoice'), {'phone': '0712345678'})
        self.assertEqual(Payment.objects.count(), 1)
        self.client.post(reverse('bookings:cancel', args=[self.booking.pk]))
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, 'confirmed')

    def test_decline_and_bad_phone(self):
        self.client.post(self.url('invoice'), {'phone': '12345'})
        self.assertFalse(Payment.objects.exists())
        self.assertEqual(self.pay('decline').status, 'failed')

    def test_others_cannot_see_or_record_cash(self):
        self.assertEqual(self.client.post(self.url('cash')).status_code, 403)
        self.client.force_login(User.objects.create_user('other', password='x-Long-pass-91'))
        for name in ('invoice', 'invoice_pdf', 'receipt_pdf'):
            self.assertEqual(self.client.get(self.url(name)).status_code, 404)

    def test_manager_records_cash(self):
        self.client.force_login(self.manager)
        self.client.post(self.url('cash'))
        self.assertEqual(Payment.objects.get().method, 'cash')

    def test_no_invoice_while_pending(self):
        Booking.objects.update(status='pending')
        self.assertEqual(self.client.get(self.url('invoice')).status_code, 404)
        self.assertFalse(Invoice.objects.exists())

    @override_settings(MPESA_SIMULATE=False)
    def test_simulation_switched_off(self):
        self.assertEqual(self.client.post(self.url('invoice'), {'phone': '0712345678'}).status_code, 404)
        self.assertFalse(Payment.objects.exists())
