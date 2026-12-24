from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from apps.accounts.models import User
from .models import Quotation


@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.InMemoryStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'}})
class RequestTests(TestCase):
    def test_carpet_request_needs_size_and_keeps_photo_private(self):
        user = User.objects.create_user('ann', password='x')
        self.client.force_login(user)
        url = reverse('quotations:request', args=['carpet'])
        data = BytesIO()
        Image.new('RGB', (20, 20)).save(data, 'PNG')
        upload = lambda: SimpleUploadedFile('a.png', data.getvalue(), 'image/png')
        self.client.post(url, {'photo': upload()})
        self.assertFalse(Quotation.objects.exists())
        self.client.post(url, {'photo': upload(), 'length': '2', 'width': '3'})
        quote = Quotation.objects.get()
        photo = reverse('quotations:photo', args=[quote.pk])
        self.assertEqual(self.client.get(photo).status_code, 200)
        self.client.force_login(User.objects.create_user('bob', password='x'))
        self.assertEqual(self.client.get(photo).status_code, 404)
