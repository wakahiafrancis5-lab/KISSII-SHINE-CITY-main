from django import forms
from .models import Quotation


class QuotationForm(forms.ModelForm):
    class Meta:
        model = Quotation
        fields = ['details']
        widgets = {'details': forms.Textarea(attrs={'rows': 5})}
