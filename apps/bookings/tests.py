from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.quotations.models import Quotation
from apps.services.models import Service
from .models import Booking


class Stage3Tests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('amina', password='x-Long-pass-91')
        self.service = Service.objects.get(slug='sofa')
        self.option = self.service.options.create(name='Test size', price=Decimal('100'))
        self.visit = {'date': timezone.localdate() + timedelta(days=2), 'slot': 'morning', 'address': 'Kisii'}
        self.client.force_login(self.user)

    def book(self, **extra):
        data = {**self.visit, 'option': self.option.pk, 'quantity': 3, **extra}
        return self.client.post(reverse('bookings:book', args=['sofa']), data)

    def test_total_is_computed_on_server(self):
        self.book(total='1')
        self.assertEqual(Booking.objects.get().total, Decimal('300'))

    def test_bad_input_rejected(self):
        self.book(date=timezone.localdate())
        self.book(quantity=0)
        self.assertFalse(Booking.objects.exists())

    def test_role_cannot_be_chosen(self):
        self.client.logout()
        self.client.post(reverse('accounts:register'), {
            'username': 'new', 'role': 'manager', 'next': 'https://evil.example',
            'password1': 'x-Long-pass-91', 'password2': 'x-Long-pass-91'})
        self.assertEqual(User.objects.get(username='new').role, 'customer')

    def test_others_cannot_cancel_and_lifecycle_holds(self):
        self.book()
        booking = Booking.objects.get()
        self.client.force_login(User.objects.create_user('other'))
        self.assertEqual(self.client.post(reverse('bookings:cancel', args=[booking.pk])).status_code, 404)
        with self.assertRaises(Exception):
            booking.move_to('completed')

    def test_quote_accepted_once(self):
        quote = Quotation.objects.create(customer=self.user, service=self.service, details='x',
                                         amount=Decimal('500'), status='sent')
        url = reverse('quotations:accept', args=[quote.pk])
        data = {**self.visit, 'seen': '500.00'}
        self.client.post(url, data)
        self.assertEqual(self.client.post(url, data).status_code, 404)
        self.assertEqual(Booking.objects.get().total, Decimal('500'))

    def test_pages_render(self):
        Quotation.objects.create(customer=self.user, service=self.service, details='x', amount=5, status='sent')
        self.book()
        for url in ('/account/', '/book/sofa/', '/quote/sofa/', '/services/sofa/'):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertRedirects(self.client.get('/book/car/'), '/quote/car/')

    def test_changed_quote_price_is_not_accepted(self):
        quote = Quotation.objects.create(customer=self.user, service=self.service, details='x',
                                         amount=Decimal('500'), status='sent')
        url = reverse('quotations:accept', args=[quote.pk])
        self.assertContains(self.client.get(url), 'name="seen" value="500.00"')
        Quotation.objects.filter(pk=quote.pk).update(amount=900)
        self.client.post(url, {**self.visit, 'seen': '500.00'})
        self.assertFalse(Booking.objects.exists())

    def test_full_slot_is_refused(self):
        for _ in range(4):
            self.book()
        self.assertEqual(Booking.objects.count(), 3)
