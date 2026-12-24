from decimal import Decimal

from django import forms

from .models import Item


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['name', 'unit', 'reorder_level']


class StockForm(forms.Form):
    item = forms.ModelChoiceField(Item.objects.all())
    action = forms.ChoiceField(choices=[('in', 'Add stock'), ('out', 'Use stock')])
    amount = forms.DecimalField(max_digits=9, decimal_places=2, min_value=Decimal('0.01'))
    note = forms.CharField(max_length=120, required=False)
