from django.db import migrations

TEXT = {
    'car': 'Interior and exterior detailing: vacuuming, seat and carpet treatment, dashboard, trim and glass. Tell us your vehicle type and its condition.',
    'sofa': 'Fabric and seat cleaning to lift spills, body oils and dust. Tell us the number of seats or the shape, and the fabric if you know it.',
    'mattress': 'Surface cleaning and stain treatment. Tell us the size and any marks or odours, and allow time for drying.',
    'carpet': 'Extraction cleaning for rugs and fitted carpet. Measure the length and width if you can.',
    'upholstery': 'Cleaning for dining and office chairs, headboards and other fabric pieces. Tell us how many items you have.',
}


def seed(apps, schema_editor):
    Service = apps.get_model('services', 'Service')
    for slug, text in TEXT.items():
        Service.objects.filter(slug=slug, description='').update(description=text)
    FAQ = apps.get_model('core', 'FAQ')
    for i, (q, a) in enumerate([
        ('Do you come to me?', 'Share your location when you contact us and we will confirm whether we cover it.'),
        ('Will every stain come out?', 'Not always. Age, fabric and cause all matter, and we will say so if a mark may remain.'),
        ('Can I book online?', 'Online booking is not open yet. Send us a message and we will reply about your job.'),
    ]):
        FAQ.objects.get_or_create(question=q, defaults={'answer': a, 'order': i})


class Migration(migrations.Migration):
    dependencies = [('services', '0003_service_description_service_price_from'), ('core', '0002_contactmessage_faq_testimonial_sitesettings_about_and_more')]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
