from django import forms

from apps.accounts.models import User
from apps.bookings.models import Booking


class AssignForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['cleaners']
        widgets = {'cleaners': forms.CheckboxSelectMultiple}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['cleaners'].queryset = User.objects.filter(role=User.Role.CLEANER, is_active=True)

    def clean_cleaners(self):
        chosen, job = self.cleaned_data['cleaners'], self.instance
        if job.status in ('completed', 'cancelled'):
            raise forms.ValidationError('This booking is closed.')
        busy = [u.username for u in chosen if u.jobs.filter(date=job.date, slot=job.slot)
                .exclude(pk=job.pk).exclude(status__in=('cancelled', 'completed')).exists()]
        if busy:
            raise forms.ValidationError(f"Already booked at that time: {', '.join(busy)}.")
        return chosen


class PriceForm(forms.Form):
    amount = forms.DecimalField(min_value=1, max_digits=12, decimal_places=2)
