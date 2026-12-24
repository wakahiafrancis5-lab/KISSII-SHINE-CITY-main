
from datetime import timedelta
from io import BytesIO
from tempfile import mkdtemp

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from apps.accounts.models import User
from apps.bookings.models import Booking, Review
from apps.services.models import Service


@override_settings(MEDIA_ROOT=mkdtemp())
class JobPhotoTests(TestCase):
    def setUp(self):
        make = lambda name, **kw: User.objects.create_user(name, password='x-Long-pass-91', **kw)
        self.customer, self.other = make('amina'), make('zed')
        self.cleaner = make('otieno', role='cleaner')
        self.job = Booking.objects.create(
            customer=self.customer, service=Service.objects.get(slug='sofa'), total=500,
            date=timezone.localdate() + timedelta(days=2), slot='morning', address='Kisii', status='confirmed')
        self.job.cleaners.add(self.cleaner)

    def send(self, data):
        return self.client.post(reverse('bookings:photo_upload', args=[self.job.pk]),
                                {'kind': 'before', 'image': SimpleUploadedFile('a.png', data)})

    def test_upload_and_privacy(self):
        png = BytesIO()
        Image.new('RGB', (2000, 1000)).save(png, 'PNG')
        self.client.force_login(self.other)
        self.assertEqual(self.send(png.getvalue()).status_code, 404)
        self.client.force_login(self.cleaner)
        self.send(b'not a photo')
        self.assertEqual(self.job.photos.count(), 0)
        self.send(png.getvalue())
        photo = self.job.photos.get()
        self.assertEqual(photo.image.width, 1600)
        self.assertTrue(self.customer.notifications.filter(text__startswith='New photos').exists())
        url = reverse('bookings:photo', args=[photo.pk])
        for user, code in ((self.other, 404), (self.customer, 200)):
            self.client.force_login(user)
            self.assertEqual(self.client.get(url).status_code, code)
        self.assertContains(self.client.get(reverse('bookings:mine')), url)


class ReviewTests(TestCase):
    def test_review_then_publish_and_remove(self):
        customer = User.objects.create_user('amina', password='x-Long-pass-91', first_name='Amina')
        boss = User.objects.create_user('boss', password='x-Long-pass-91', role='manager')
        job = Booking.objects.create(
            customer=customer, service=Service.objects.get(slug='sofa'), total=500,
            date=timezone.localdate(), slot='morning', address='Kisii', status='confirmed')
        url = reverse('bookings:review', args=[job.pk])
        data = {'rating': '5', 'comment': 'Very clean work'}
        self.client.force_login(customer)
        self.assertEqual(self.client.post(url, data).status_code, 404)  # not completed yet
        Booking.objects.filter(pk=job.pk).update(status='completed')
        self.client.post(url, data)
        self.client.post(url, data)
        review = Review.objects.get()
        public = reverse('core:testimonials')
        self.assertNotContains(self.client.get(public), 'Very clean work')
        self.assertEqual(self.client.post(reverse('bookings:reviews'), {'id': review.pk}).status_code, 403)
        self.client.force_login(boss)
        self.client.post(reverse('bookings:reviews'), {'id': review.pk})
        self.assertContains(self.client.get(public), 'Very clean work')
        self.client.post(reverse('bookings:reviews'), {'id': review.pk})
        self.assertNotContains(self.client.get(public), 'Very clean work')
