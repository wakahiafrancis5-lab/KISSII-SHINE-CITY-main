from django import forms

from apps.bookings.photos import MAX_BYTES
from .models import Quotation


class QuotationForm(forms.ModelForm):
    photo = forms.ImageField(label='Photo of the item', widget=forms.FileInput(attrs={'accept': 'image/*'}))

    class Meta:
        model = Quotation
        fields = ['car_type', 'length', 'width', 'weight', 'details', 'photo']
        widgets = {'details': forms.Textarea(attrs={'rows': 4})}
        labels = {'details': 'Anything else we should know?'}

    def __init__(self, *args, service, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['details'].required = False
        if service.slug == 'car':
            for name in ('length', 'width', 'weight'):
                del self.fields[name]
            self.fields['car_type'].required = True
        else:
            del self.fields['car_type']
            if service.slug == 'carpet':
                self.fields['length'].required = self.fields['width'].required = True

    def clean_photo(self):
        photo = self.cleaned_data['photo']
        if photo.size > MAX_BYTES:
            raise forms.ValidationError('The photo must be 8 MB or smaller.')
        return photo
