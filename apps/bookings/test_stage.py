from datetime import date

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.services.models import Service
from .models import Booking


class StageTests(TestCase):
    def test_manager_updates_customer_and_stages_only_move_forward(self):
        customer = User.objects.create_user('cust')
        job = Booking.objects.create(customer=customer, service=Service.objects.get(slug='carpet'), total=1500,
                                     date=date(2030, 1, 7), slot='morning', address='Kisii', status='confirmed')
        url = lambda stage: reverse('operations:stage', args=[job.pk, stage])
        self.client.force_login(customer)
        self.client.post(url('cleaned'))
        job.refresh_from_db()
        self.assertEqual(job.stage, '')
        self.client.force_login(User.objects.create_user('boss', role=User.Role.MANAGER))
        self.client.post(url('cleaned'))
        self.client.post(url('collected'))
        job.refresh_from_db()
        self.assertEqual(job.stage, 'cleaned')
        self.assertIn('prepare to pay KSh 1,500', customer.notifications.first().text)
