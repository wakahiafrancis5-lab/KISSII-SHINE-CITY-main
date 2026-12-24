from django.db import models


class SiteSettings(models.Model):
    """Single row (pk=1) holding business details."""
    business_name = models.CharField(max_length=80, default='Kissii Shine City')
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=160, blank=True)
    opening_hours = models.CharField(max_length=120, blank=True)

    jobs_per_slot = models.PositiveSmallIntegerField('bookings accepted per morning or afternoon', default=3)

    hero_title = models.CharField(max_length=80, default='See the shine come back.')
    hero_text = models.CharField(max_length=220, default='Deep cleaning for cars, sofas, mattresses and carpets.')
    about = models.TextField(blank=True, default='We deep clean vehicles, furniture, mattresses and carpets.')

    class Meta:
        verbose_name_plural = 'site settings'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.business_name
class FAQ(models.Model):
    question = models.CharField(max_length=160)
    answer = models.TextField()
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'pk']
        verbose_name = 'FAQ'

    def __str__(self):
        return self.question


class Testimonial(models.Model):
    """Only real customer words, entered and approved by an administrator."""
    name = models.CharField(max_length=80)
    quote = models.TextField(max_length=500)
    is_published = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return self.name


class GalleryItem(models.Model):
    caption = models.CharField(max_length=140)
    service = models.ForeignKey('services.Service', null=True, blank=True, on_delete=models.SET_NULL)
    before = models.ImageField(upload_to='gallery/')
    after = models.ImageField(upload_to='gallery/')
    is_approved = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return self.caption


class ContactMessage(models.Model):
    name = models.CharField(max_length=80)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    message = models.TextField(max_length=2000)
    handled = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f'{self.name} ({self.phone})'
