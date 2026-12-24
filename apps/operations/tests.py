from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.bookings.models import Booking
from apps.core.models import ContactMessage, SiteSettings
from apps.quotations.models import Quotation
from apps.services.models import Service


class Stage4Tests(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user('boss', role='manager')
        self.cleaner = User.objects.create_user('joe', role='cleaner')
        self.customer = User.objects.create_user('amina')
        self.service = Service.objects.get(slug='carpet')
        self.date = timezone.localdate() + timedelta(days=2)
        self.job = self.make()

    def make(self):
        return Booking.objects.create(customer=self.customer, service=self.service, total=10,
                                      date=self.date, slot='morning', address='x')

    def test_carpet_priced_by_area_and_slot_limit(self):
        option = self.service.options.create(name='Rug', price=Decimal('100'), per_sqm=True)
        self.client.force_login(self.customer)
        data = {'option': option.pk, 'quantity': 2, 'length': '3', 'width': '2',
                'date': self.date, 'slot': 'afternoon', 'address': 'x'}
        url = reverse('bookings:book', args=['carpet'])
        self.client.post(url, data)
        self.assertEqual(Booking.objects.latest('pk').total, Decimal('1200'))
        SiteSettings.objects.update_or_create(pk=1, defaults={'jobs_per_slot': 1})
        self.client.post(url, data)
        self.assertEqual(Booking.objects.count(), 2)

    def test_pages_and_permissions(self):
        ContactMessage.objects.create(name='a', phone='1', message='hi')
        Quotation.objects.create(customer=self.customer, service=self.service, details='d')
        staff = ['/staff/', '/staff/bookings/', f'/staff/bookings/{self.job.pk}/', '/staff/schedule/',
                 '/staff/schedule/?from=2026-13-45', '/staff/quotes/', '/staff/messages/', '/staff/team/']
        self.client.force_login(self.customer)
        for url in staff + ['/staff/jobs/']:
            self.assertEqual(self.client.get(url).status_code, 403, url)
        self.client.force_login(self.manager)
        for url in staff:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_assign_work_and_cleaner_limits(self):
        other = self.make()
        self.client.force_login(self.manager)
        self.client.post(f'/staff/bookings/{self.job.pk}/', {'cleaners': [self.cleaner.pk]})
        self.client.post(f'/staff/bookings/{other.pk}/', {'cleaners': [self.cleaner.pk]})
        self.assertFalse(other.cleaners.exists())  # double booking refused
        self.client.post(f'/staff/bookings/{self.job.pk}/move/confirmed/')
        self.client.force_login(self.cleaner)
        self.assertEqual(self.client.get('/staff/jobs/').status_code, 200)
        self.assertEqual(self.client.post(f'/staff/bookings/{other.pk}/move/in_progress/').status_code, 404)
        self.assertEqual(self.client.post(f'/staff/bookings/{self.job.pk}/move/cancelled/').status_code, 403)
        self.client.post(f'/staff/bookings/{self.job.pk}/move/in_progress/')
        self.job.refresh_from_db()
        self.assertEqual(self.job.status, 'in_progress')

    def test_manager_prices_quote(self):
        quote = Quotation.objects.create(customer=self.customer, service=self.service, details='d')
        self.client.force_login(self.manager)
        self.client.post('/staff/quotes/', {'id': quote.pk, 'amount': '900'})
        quote.refresh_from_db()
        self.assertEqual((quote.status, quote.amount), ('sent', Decimal('900')))
