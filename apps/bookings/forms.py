from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

from django import forms
from django.utils import timezone

from apps.core.models import SiteSettings
from apps.services.models import ServiceOption
from .models import Booking


class VisitForm(forms.ModelForm):
    """When and where. Shared by direct bookings and accepted quotations."""
    class Meta:
        model = Booking
        fields = ['date', 'slot', 'address', 'notes']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'}), 'notes': forms.Textarea(attrs={'rows': 3})}

    def clean_date(self):
        date, today = self.cleaned_data['date'], timezone.localdate()
        if not today < date <= today + timedelta(days=180):
            raise forms.ValidationError('Choose a date from tomorrow up to six months ahead.')
        return date

    def clean(self):
        # Locks the settings row so two people cannot take the last place at once;
        # the calling view must be atomic and save the booking before it returns.
        data = super().clean()
        date, slot = data.get('date'), data.get('slot')
        if date and slot:
            limit = SiteSettings.objects.select_for_update().get_or_create(pk=1)[0].jobs_per_slot
            if Booking.objects.filter(date=date, slot=slot).exclude(status='cancelled').count() >= limit:
                self.add_error('slot', 'That time is fully booked. Choose another day or time.')
        return data


class BookingForm(VisitForm):
    option = forms.ModelChoiceField(queryset=ServiceOption.objects.none())
    quantity = forms.IntegerField(min_value=1, max_value=50, initial=1)
    length = forms.DecimalField(label='Length (metres)', min_value=Decimal('0.5'), max_value=30, decimal_places=2, required=False)
    width = forms.DecimalField(label='Width (metres)', min_value=Decimal('0.5'), max_value=30, decimal_places=2, required=False)
    field_order = ['option', 'length', 'width', 'quantity']

    def __init__(self, *args, service, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['option'].queryset = service.options.filter(is_active=True, price__isnull=False)
        if not self.fields['option'].queryset.filter(per_sqm=True).exists():
            del self.fields['length'], self.fields['width']

    def clean(self):
        data = super().clean()
        option, qty = data.get('option'), data.get('quantity')
        if option and qty:
            area = None
            if option.per_sqm:
                length, width = data.get('length'), data.get('width')
                if not (length and width):
                    raise forms.ValidationError('Enter the length and width in metres.')
                area = (length * width).quantize(Decimal('0.01'))
            data['area'] = area
            data['total'] = (option.price * qty * (area or 1)).quantize(Decimal('1'), ROUND_HALF_UP)
        return data
