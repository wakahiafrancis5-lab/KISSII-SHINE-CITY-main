import re

from django import forms

from .models import Expense


class PhoneForm(forms.Form):
    phone = forms.CharField(label='M-Pesa phone number', max_length=16,
                            widget=forms.TextInput(attrs={'inputmode': 'tel', 'placeholder': '0712 345 678'}))

    def clean_phone(self):
        digits = re.sub(r'[\s\-+]', '', self.cleaned_data['phone'])
        match = re.fullmatch(r'(?:254|0)([17]\d{8})', digits)
        if not match:
            raise forms.ValidationError('Enter a Kenyan number, such as 0712 345 678.')
        return '254' + match[1]


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['date', 'category', 'description', 'amount']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}
