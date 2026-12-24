from django.db import migrations


def reorder(apps, schema_editor):
    Service = apps.get_model('services', 'Service')
    for position, slug in enumerate(('carpet', 'car', 'sofa', 'mattress', 'upholstery')):
        Service.objects.filter(slug=slug).update(order=position)


class Migration(migrations.Migration):
    dependencies = [('services', '0006_serviceoption_per_sqm')]
    operations = [migrations.RunPython(reorder, migrations.RunPython.noop)]
