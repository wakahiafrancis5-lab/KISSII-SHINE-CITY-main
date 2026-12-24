from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [('bookings', '0005_bookingmessage')]

    operations = [
        migrations.AddField('booking', 'stage', models.CharField(
            blank=True, max_length=12, verbose_name='progress', choices=[
                ('collecting', 'On the way to collect'), ('collected', 'Item collected'),
                ('cleaned', 'Cleaning completed'), ('delivering', 'Delivery started'), ('delivered', 'Delivered')])),
    ]
