from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.billing import services as billing
from apps.bookings.models import Booking
from apps.quotations.models import Quotation
from apps.services.models import Service


class NotificationTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user('amina', password='x-Long-pass-91')
        self.manager = User.objects.create_user('boss', password='x-Long-pass-91', role='manager')
        self.cleaner = User.objects.create_user('otieno', password='x-Long-pass-91', role='cleaner')
        self.service = Service.objects.get(slug='sofa')

    def booking(self):
        return Booking.objects.create(customer=self.customer, service=self.service, total=Decimal('500'),
                                      date=timezone.localdate() + timedelta(days=2), slot='morning', address='Kisii')

    def texts(self, user):
        return [n.text for n in user.notifications.all()]

    def test_booking_flows_both_ways(self):
        job = self.booking()
        self.assertIn('New Booking', self.texts(self.manager)[0])
        self.client.force_login(self.manager)
        self.client.post(reverse('operations:booking', args=[job.pk]), {'cleaners': [self.cleaner.pk]})
        self.client.post(reverse('operations:move', args=[job.pk, 'confirmed']))
        self.assertIn('confirmed', self.texts(self.customer)[0])
        self.assertIn('confirmed', self.texts(self.cleaner)[0])
        self.assertIn('assigned', self.texts(self.cleaner)[1])
        self.assertEqual(len(self.texts(self.manager)), 1)  # not told about own actions

    def test_team_and_schedule_changes_reach_people(self):
        job = self.booking()
        job.cleaners.add(self.cleaner)
        self.assertIn('team has been assigned', self.texts(self.customer)[0])
        job.date += timedelta(days=1)
        job.save()
        self.assertIn('details changed', self.texts(self.customer)[0])
        self.assertIn('details changed', self.texts(self.cleaner)[0])
        count = len(self.texts(self.customer))
        job.save()  # nothing changed, nothing sent
        self.assertEqual(len(self.texts(self.customer)), count)

    def test_quote_price_and_answer(self):
        quote = Quotation.objects.create(customer=self.customer, service=self.service, details='Sofa')
        self.client.force_login(self.manager)
        self.client.post(reverse('operations:quotes'), {'id': quote.pk, 'amount': '1500'})
        self.assertIn('1,500', self.texts(self.customer)[0])
        self.client.force_login(self.customer)
        self.client.post(reverse('quotations:decline', args=[quote.pk]))
        self.assertIn('declined', self.texts(self.manager)[0])

    def test_payment_and_contact_message(self):
        job = self.booking()
        job.move_to('confirmed')
        billing.record_cash(billing.invoice_for(job), self.manager)
        self.assertIn('Payment', self.texts(self.customer)[0])
        self.client.post(reverse('core:contact'), {'name': 'Jo', 'phone': '0712345678', 'message': 'Hello there'})
        self.assertIn('New message from Jo', self.texts(self.manager)[0])

    def test_feed_is_private_and_incremental(self):
        self.booking()
        feed = reverse('notifications:feed')
        self.assertEqual(self.client.get(feed).status_code, 403)
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get(feed).json()['items'], [])
        self.client.force_login(self.manager)
        data = self.client.get(feed).json()
        self.assertEqual((data['unread'], len(data['items'])), (1, 1))
        self.assertEqual(self.client.get(feed, {'after': data['last']}).json()['items'], [])
        self.assertEqual(self.client.get(feed, {'after': '9' * 30}).status_code, 200)
        self.client.get(reverse('notifications:list'))
        self.assertEqual(self.client.get(feed).json()['unread'], 0)
