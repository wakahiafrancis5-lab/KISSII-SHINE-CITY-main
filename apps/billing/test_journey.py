from datetime import timedelta
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from apps.accounts.models import User
from apps.bookings.models import Booking
from apps.quotations.models import Quotation
from apps.services.models import Service


@override_settings(MPESA_SIMULATE=True, STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.InMemoryStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'}})
class JourneyTests(TestCase):
    def test_quote_to_receipt(self):
        customer = User.objects.create_user('cust')
        manager = User.objects.create_user('boss', role=User.Role.MANAGER)
        service = Service.objects.get(slug='carpet')

        self.client.force_login(customer)
        data = BytesIO()
        Image.new('RGB', (20, 20)).save(data, 'PNG')
        self.client.post(reverse('quotations:request', args=[service.slug]), {
            'details': 'Two carpets', 'length': '2', 'width': '3',
            'photo': SimpleUploadedFile('a.png', data.getvalue(), 'image/png')})
        quote = Quotation.objects.get()

        self.client.force_login(manager)
        self.client.post(reverse('operations:quotes'), {'id': quote.pk, 'amount': '1500'})

        self.client.force_login(customer)
        self.client.post(reverse('quotations:accept', args=[quote.pk]), {
            'seen': '1500.00', 'date': timezone.localdate() + timedelta(2), 'slot': 'morning', 'address': 'Kisii'})
        booking = Booking.objects.get()
        invoice_url = reverse('billing:invoice', args=[booking.pk])
        self.assertEqual(self.client.get(invoice_url).status_code, 404)  # not confirmed yet

        self.client.force_login(manager)
        self.client.post(reverse('operations:move', args=[booking.pk, 'confirmed']))

        self.client.force_login(customer)
        response = self.client.post(invoice_url, {'phone': '0712345678'})
        self.assertEqual(response.status_code, 302)
        self.client.post(response.url, {'decision': 'approve'})
        receipt = self.client.get(reverse('billing:receipt_pdf', args=[booking.pk]))
        self.assertEqual(receipt['Content-Type'], 'application/pdf')
        self.assertEqual(booking.invoice.payment.amount, 1500)

    def test_cleaner_jobs_queries_do_not_grow(self):
        cleaner = User.objects.create_user('wash', role=User.Role.CLEANER)
        customer = User.objects.create_user('cust')
        self.client.force_login(cleaner)

        def add_job():
            Booking.objects.create(customer=customer, service=Service.objects.get(slug='car'), total=1,
                                   date=timezone.localdate(), slot='morning', address='a',
                                   status='confirmed').cleaners.add(cleaner)

        def count():
            from django.db import connection
            from django.test.utils import CaptureQueriesContext
            with CaptureQueriesContext(connection) as queries:
                self.client.get(reverse('operations:jobs'))
            return len(queries)

        add_job()
        one = count()
        add_job()
        add_job()
        self.assertEqual(count(), one)
