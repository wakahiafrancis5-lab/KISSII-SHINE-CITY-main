from decimal import Decimal

import django.core.validators
from django.db import migrations, models

import apps.quotations.models


def number(name, digits, places):
    return models.DecimalField(blank=True, decimal_places=places, max_digits=digits, null=True,
                               validators=[django.core.validators.MinValueValidator(Decimal('0.1'))],
                               verbose_name=name)


class Migration(migrations.Migration):

    dependencies = [('quotations', '0002_quotationmessage')]

    operations = [
        migrations.AddField('quotation', 'car_type', models.CharField(
            blank=True, max_length=10, choices=[('saloon', 'Saloon'), ('hatchback', 'Hatchback'), ('suv', 'SUV'),
                                                ('pickup', 'Pickup'), ('van', 'Van'), ('other', 'Other')])),
        migrations.AddField('quotation', 'length', number('length (metres)', 5, 2)),
        migrations.AddField('quotation', 'width', number('width (metres)', 5, 2)),
        migrations.AddField('quotation', 'weight', number('weight in kg (optional)', 6, 1)),
        migrations.AddField('quotation', 'photo', models.ImageField(
            blank=True, upload_to=apps.quotations.models.quote_photo_path)),
    ]
