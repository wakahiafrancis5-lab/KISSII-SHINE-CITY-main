from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models, transaction


class Item(models.Model):
    name = models.CharField(max_length=80, unique=True)
    unit = models.CharField(max_length=20, help_text='For example litres, pieces, kg')
    quantity = models.DecimalField('in stock', max_digits=9, decimal_places=2, default=0, editable=False)
    reorder_level = models.DecimalField('warn at or below', max_digits=9, decimal_places=2, default=0,
                                        validators=[MinValueValidator(0)])

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def low(self):
        return self.quantity <= self.reorder_level

    @transaction.atomic
    def adjust(self, change, user, note=''):
        """The only way stock changes, so every change leaves a record."""
        current = type(self).objects.select_for_update().get(pk=self.pk).quantity
        if current + change < 0:
            raise ValidationError(f'Only {current} {self.unit} of {self.name} in stock.')
        self.quantity = current + change
        self.save(update_fields=['quantity'])
        self.movements.create(change=change, note=note, user=user)


class Movement(models.Model):
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='movements')
    change = models.DecimalField(max_digits=9, decimal_places=2)
    note = models.CharField(max_length=120, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created', '-pk']
