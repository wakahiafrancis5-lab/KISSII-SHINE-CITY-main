from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse


class Service(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True)
    summary = models.CharField(max_length=180)
    options_note = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)
    price_from = models.DecimalField('starting price (KSh)', max_digits=10, decimal_places=2, null=True, blank=True,
                                     validators=[MinValueValidator(0)], help_text='Leave empty to show "Price on request".')
    image = models.ImageField(upload_to='services/', blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return self.name
    def get_absolute_url(self):
        return reverse('core:service', args=[self.slug])

    @property
    def fallback_image(self):
        return {'sofa': 'images/services/sofa.jpg', 'car': 'images/results/car-interior.jpg', 'carpet': 'images/services/carpet-extraction.jpg', 'mattress': 'images/services/mattress.jpg'}.get(self.slug, '')


class ServiceOption(models.Model):
    """A bookable size or type. A blank price means it must be quoted."""
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='options')
    name = models.CharField(max_length=80)
    price = models.DecimalField('price per unit (KSh)', max_digits=10, decimal_places=2, null=True, blank=True,
                                validators=[MinValueValidator(1)])
    per_sqm = models.BooleanField('price is per square metre', default=False,
                                  help_text='Tick for carpets: the customer enters length and width.')
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['service__order', 'order', 'name']
        constraints = [models.UniqueConstraint(fields=['service', 'name'], name='unique_service_option')]

    def __str__(self):
        price = f'KSh {self.price:,.0f}' if self.price is not None else 'quote needed'
        unit = ' per m²' if self.per_sqm and self.price is not None else ''
        return f'{self.name} ({price}{unit})'
