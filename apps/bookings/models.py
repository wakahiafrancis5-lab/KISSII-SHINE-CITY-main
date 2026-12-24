from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        IN_PROGRESS = 'in_progress', 'In progress'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    class Slot(models.TextChoices):
        MORNING = 'morning', 'Morning'
        AFTERNOON = 'afternoon', 'Afternoon'

    class Stage(models.TextChoices):
        """Where the item is, for jobs the company collects. Listed in the order they happen."""
        COLLECTING = 'collecting', 'On the way to collect'
        COLLECTED = 'collected', 'Item collected'
        CLEANED = 'cleaned', 'Cleaning completed'
        DELIVERING = 'delivering', 'Delivery started'
        DELIVERED = 'delivered', 'Delivered'

    TRANSITIONS = {
        'pending': {'confirmed', 'cancelled'},
        'confirmed': {'in_progress', 'cancelled'},
        'in_progress': {'completed'},
    }

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='bookings')
    service = models.ForeignKey('services.Service', on_delete=models.PROTECT)
    option_name = models.CharField(max_length=80, blank=True)
    quantity = models.PositiveSmallIntegerField(default=1)
    area = models.DecimalField('area each (m²)', max_digits=6, decimal_places=2, null=True, blank=True)
    cleaners = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='jobs')
    total = models.DecimalField('total (KSh)', max_digits=12, decimal_places=2)
    date = models.DateField()
    slot = models.CharField(max_length=10, choices=Slot.choices)
    address = models.CharField(max_length=200)
    notes = models.TextField(blank=True, max_length=1000)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    stage = models.CharField('progress', max_length=12, choices=Stage.choices, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f'Booking #{self.pk} {self.service}'

    @property
    def can_cancel(self):
        return 'cancelled' in self.TRANSITIONS.get(self.status, ())

    @property
    def next_stages(self):
        """Stages can be skipped (a car washed on site needs no delivery) but never undone."""
        if self.status not in ('confirmed', 'in_progress', 'completed'):
            return []
        values = self.Stage.values
        done = values.index(self.stage) + 1 if self.stage else 0
        return list(self.Stage)[done:]

    @transaction.atomic
    def move_to(self, status):
        current = type(self).objects.select_for_update().get(pk=self.pk).status
        if status not in self.TRANSITIONS.get(current, ()):
            raise ValidationError(f'Cannot move a {current} booking to {status}.')
        self.status = status
        self.save(update_fields=['status'])


def job_photo_path(instance, filename):
    return f'jobs/{uuid4().hex}.jpg'


class JobPhoto(models.Model):
    class Kind(models.TextChoices):
        BEFORE = 'before', 'Before'
        AFTER = 'after', 'After'

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='photos')
    kind = models.CharField(max_length=6, choices=Kind.choices)
    image = models.ImageField(upload_to=job_photo_path)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-kind', 'pk']  # before photos first


class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='review')
    rating = models.PositiveSmallIntegerField(choices=[(n, f'{n} out of 5') for n in range(5, 0, -1)])
    comment = models.TextField(max_length=500, blank=True)
    testimonial = models.OneToOneField('core.Testimonial', null=True, blank=True, on_delete=models.SET_NULL)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-pk']


class BookingMessage(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='+')
    text = models.TextField(max_length=1000)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['pk']
