import re

from django.core import mail
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User


class LoginLimitTests(TestCase):
    def test_locked_after_five_wrong_tries(self):
        cache.clear()
        User.objects.create_user('amina', password='x-Long-pass-91')
        url = reverse('accounts:login')
        right = {'username': 'amina', 'password': 'x-Long-pass-91'}
        for _ in range(5):
            self.client.post(url, {'username': 'amina', 'password': 'wrong'})
        self.assertContains(self.client.post(url, right), 'Login failed')
        cache.clear()
        self.assertEqual(self.client.post(url, right).status_code, 302)


class PasswordResetTests(TestCase):
    def test_reset_by_email(self):
        user = User.objects.create_user('amina', email='amina@example.com', password='x-Long-pass-91')
        self.assertContains(self.client.get(reverse('accounts:login')), 'Forgot your password?')
        self.client.post(reverse('accounts:password_reset'), {'email': user.email})
        link = re.search(r'/account/password-reset/\S+/', mail.outbox[0].body).group()
        page = self.client.get(link, follow=True)
        new = 'another-Long-pass-77'
        self.client.post(page.request['PATH_INFO'], {'new_password1': new, 'new_password2': new})
        user.refresh_from_db()
        self.assertTrue(user.check_password(new))
