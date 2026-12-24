from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.bookings.models import Booking
from apps.quotations.models import Quotation
from apps.services.models import Service


class ThreadTests(TestCase):
    def setUp(self):
        make = lambda name, **kw: User.objects.create_user(name, password='x-Long-pass-91', **kw)
        self.customer, self.other = make('amina'), make('other')
        self.manager, self.cleaner = make('boss', role='manager'), make('otieno', role='cleaner')
        self.job = Booking.objects.create(
            customer=self.customer, service=Service.objects.get(slug='sofa'), total=Decimal('500'),
            date=timezone.localdate() + timedelta(days=2), slot='morning', address='Kisii')
        self.url = reverse('bookings:thread', args=[self.job.pk])

    def send(self, user, text):
        self.client.force_login(user)
        return self.client.post(self.url, {'text': text})

    def unread(self, user):
        return user.notifications.filter(url=self.url, read=False).count()

    def test_both_sides_are_alerted_and_reading_clears_it(self):
        self.send(self.customer, 'Can you come at 9?')
        self.assertEqual((self.unread(self.manager), self.unread(self.customer)), (1, 0))
        self.send(self.manager, 'Yes, <b>9</b> is fine.')
        self.assertEqual((self.unread(self.manager), self.unread(self.customer)), (0, 1))
        self.client.force_login(self.customer)
        page = self.client.get(self.url)
        self.assertContains(page, '&lt;b&gt;9&lt;/b&gt;')
        self.assertEqual(self.unread(self.customer), 0)

    def test_only_the_customer_and_managers(self):
        for user in (self.other, self.cleaner):
            self.assertEqual(self.send(user, 'hi').status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.assertEqual(self.job.messages.count(), 0)

    def test_empty_message_is_rejected(self):
        self.send(self.customer, '   ')
        self.assertEqual(self.job.messages.count(), 0)


class QuoteThreadTests(TestCase):
    def setUp(self):
        make = lambda name, **kw: User.objects.create_user(name, password='x-Long-pass-91', **kw)
        self.customer, self.other = make('amina'), make('other')
        self.manager, self.cleaner = make('boss', role='manager'), make('otieno', role='cleaner')
        quote = Quotation.objects.create(
            customer=self.customer, service=Service.objects.get(slug='sofa'), details='Big sofa')
        self.url = reverse('quotations:thread', args=[quote.pk])

    def send(self, user, text):
        self.client.force_login(user)
        return self.client.post(self.url, {'text': text})

    def test_messages_alert_the_other_side_both_ways(self):
        self.assertRedirects(self.send(self.customer, 'How many seats?'), self.url)
        self.assertEqual(self.manager.notifications.filter(url=self.url, read=False).count(), 1)
        self.assertRedirects(self.send(self.manager, 'Please tell us.'), self.url)
        self.assertEqual(self.customer.notifications.filter(url=self.url, read=False).count(), 1)
        self.client.force_login(self.customer)
        self.assertContains(self.client.get(self.url), 'Please tell us.')
        self.assertFalse(self.customer.notifications.filter(url=self.url, read=False).exists())

    def test_strangers_and_cleaners_are_refused(self):
        for user in (self.other, self.cleaner):
            self.assertEqual(self.send(user, 'hi').status_code, 404)
