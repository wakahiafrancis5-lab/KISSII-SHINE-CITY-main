import uuid
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


def quote_photo_path(instance, filename):
    return f'quotes/{uuid.uuid4().hex}.jpg'


class Quotation(models.Model):
    class CarType(models.TextChoices):
        SALOON = 'saloon', 'Saloon'
        HATCHBACK = 'hatchback', 'Hatchback'
        SUV = 'suv', 'SUV'
        PICKUP = 'pickup', 'Pickup'
        VAN = 'van', 'Van'
        OTHER = 'other', 'Other'

    class Status(models.TextChoices):
        REQUESTED = 'requested', 'Requested'
        SENT = 'sent', 'Priced'
        ACCEPTED = 'accepted', 'Accepted'
        DECLINED = 'declined', 'Declined'

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='quotations')
    service = models.ForeignKey('services.Service', on_delete=models.PROTECT)
    details = models.TextField('what needs cleaning', max_length=1500)
    car_type = models.CharField(max_length=10, choices=CarType.choices, blank=True)
    length = models.DecimalField('length (metres)', max_digits=5, decimal_places=2, null=True, blank=True,
                                 validators=[MinValueValidator(Decimal('0.1'))])
    width = models.DecimalField('width (metres)', max_digits=5, decimal_places=2, null=True, blank=True,
                                validators=[MinValueValidator(Decimal('0.1'))])
    weight = models.DecimalField('weight in kg (optional)', max_digits=6, decimal_places=1, null=True, blank=True,
                                 validators=[MinValueValidator(Decimal('0.1'))])
    photo = models.ImageField(upload_to=quote_photo_path, blank=True)
    amount = models.DecimalField('quoted amount (KSh)', max_digits=12, decimal_places=2, null=True, blank=True,
                                 validators=[MinValueValidator(1)])
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.REQUESTED)
    booking = models.OneToOneField('bookings.Booking', null=True, blank=True, on_delete=models.SET_NULL)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f'Quotation #{self.pk} {self.service}'

    def clean(self):
        if self.status == self.Status.SENT and self.amount is None:
            raise ValidationError({'amount': 'Enter an amount.'})


class QuotationMessage(models.Model):
    quotation = models.ForeignKey(Quotation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='+')
    text = models.TextField(max_length=1000)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['pk']
