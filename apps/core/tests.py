from django.test import TestCase
from django.urls import reverse
from apps.accounts.models import User
from apps.services.models import Service
from .models import ContactMessage, SiteSettings, Testimonial


class FoundationTests(TestCase):
    def test_homepage_lists_active_services_only(self):
        Service.objects.filter(slug='sofa').update(is_active=False)
        response = self.client.get(reverse('core:home'))
        self.assertContains(response, 'Mattress cleaning')
        self.assertNotContains(response, 'Sofa cleaning')

    def test_new_users_are_customers_without_admin_access(self):
        user = User.objects.create_user('amina', password='x-Str0ng-pass')
        self.assertEqual(user.role, User.Role.CUSTOMER)
        self.assertFalse(user.is_staff)

    def test_site_settings_stays_single_row(self):
        SiteSettings.objects.create()
        SiteSettings(phone='0700000000').save()
        self.assertEqual(SiteSettings.objects.count(), 1)
class PublicSiteTests(TestCase):
    def test_every_public_page_loads(self):
        urls = [reverse(f'core:{n}') for n in ('home', 'services', 'pricing', 'about', 'gallery', 'testimonials', 'faq', 'contact')]
        urls += [s.get_absolute_url() for s in Service.objects.all()]
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_inactive_service_page_is_hidden(self):
        Service.objects.filter(slug='sofa').update(is_active=False)
        self.assertEqual(self.client.get('/services/sofa/').status_code, 404)

    def test_price_shows_only_when_set(self):
        self.assertContains(self.client.get('/services/car/'), 'Price on request')
        Service.objects.filter(slug='car').update(price_from=1500)
        self.assertContains(self.client.get('/services/car/'), 'From KSh 1,500')

    def test_unpublished_testimonial_is_hidden(self):
        Testimonial.objects.create(name='Draft', quote='Not approved')
        self.assertNotContains(self.client.get('/testimonials/'), 'Not approved')

    def test_contact_form_saves_and_rejects_spam(self):
        data = {'name': 'Amina', 'phone': '0700000000', 'message': 'Sofa please'}
        self.client.post('/contact/', {**data, 'website': 'spam'})
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertRedirects(self.client.post('/contact/', data), '/contact/')
        self.assertEqual(ContactMessage.objects.count(), 1)
