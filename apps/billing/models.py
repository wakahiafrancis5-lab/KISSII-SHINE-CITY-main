from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Invoice(models.Model):
    BILLABLE = ('confirmed', 'in_progress', 'completed')

    booking = models.OneToOneField('bookings.Booking', on_delete=models.PROTECT, related_name='invoice')
    amount = models.DecimalField('amount (KSh)', max_digits=12, decimal_places=2)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.number

    @property
    def number(self):
        return f'INV-{self.pk:05d}'

    @property
    def payment(self):
        """The successful payment, if any."""
        return self.payments.filter(status=Payment.Status.PAID).first()

    @property
    def payable(self):
        return self.booking.status in self.BILLABLE and not self.payment


class Payment(models.Model):
    class Method(models.TextChoices):
        MPESA_TEST = 'mpesa_test', 'M-Pesa (test, no money moved)'
        CASH = 'cash', 'Cash'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PAID = 'paid', 'Paid'
        FAILED = 'failed', 'Failed'

    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name='payments')
    method = models.CharField(max_length=12, choices=Method.choices)
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.PENDING)
    amount = models.DecimalField('amount (KSh)', max_digits=12, decimal_places=2)
    phone = models.CharField(max_length=12, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created']
        constraints = [models.UniqueConstraint(
            fields=['invoice'], condition=models.Q(status='paid'), name='one_paid_payment_per_invoice')]

    def __str__(self):
        return f'{self.invoice.number} {self.get_method_display()} {self.get_status_display()}'

    @property
    def receipt_number(self):
        return f'RCT-{self.pk:05d}'


class Expense(models.Model):
    class Category(models.TextChoices):
        SUPPLIES = 'supplies', 'Cleaning supplies'
        EQUIPMENT = 'equipment', 'Equipment'
        TRANSPORT = 'transport', 'Transport'
        WAGES = 'wages', 'Wages'
        RENT = 'rent', 'Rent and utilities'
        OTHER = 'other', 'Other'

    date = models.DateField(default=timezone.localdate)
    category = models.CharField(max_length=10, choices=Category.choices)
    description = models.CharField(max_length=160)
    amount = models.DecimalField('amount (KSh)', max_digits=12, decimal_places=2,
                                 validators=[MinValueValidator(1)])
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    class Meta:
        ordering = ['-date', '-pk']

    def __str__(self):
        return f'{self.description} (KSh {self.amount})'
