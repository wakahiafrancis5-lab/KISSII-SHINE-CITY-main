from django.db import migrations

ROWS = [
    ('Car cleaning and detailing', 'car', 'Seats, carpets, dashboard and trim brought back from dust and mud.', 'Saloon, SUV, pickup, van'),
    ('Sofa cleaning', 'sofa', 'Deep extraction that lifts spills, sweat and everyday grime.', 'Two, three, five-seater, L-shaped'),
    ('Mattress cleaning', 'mattress', 'A thorough clean for the surface you spend every night on.', 'Single, double, queen, king'),
    ('Carpet cleaning', 'carpet', 'Hot water extraction for stains and trodden-in soil.', 'Priced by size'),
    ('Upholstery cleaning', 'upholstery', 'Chairs, headboards and fabric seating, cleaned with care.', 'Home and office'),
]


def seed(apps, schema_editor):
    Service = apps.get_model('services', 'Service')
    for i, (name, slug, summary, note) in enumerate(ROWS):
        Service.objects.get_or_create(slug=slug, defaults={'name': name, 'summary': summary, 'options_note': note, 'order': i})


class Migration(migrations.Migration):
    dependencies = [('services', '0001_initial')]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
