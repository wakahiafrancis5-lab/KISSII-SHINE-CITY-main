from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render

from apps.operations.views import manager_required
from .forms import ItemForm, StockForm
from .models import Item, Movement


@manager_required
def stock(request):
    adding = request.method == 'POST' and 'new_item' in request.POST
    moving = request.method == 'POST' and 'move_stock' in request.POST
    item_form = ItemForm(request.POST if adding else None, prefix='item')
    stock_form = StockForm(request.POST if moving else None, prefix='stock')
    if adding and item_form.is_valid():
        item_form.save()
        messages.success(request, 'Item added.')
        return redirect('inventory:stock')
    if moving and stock_form.is_valid():
        data = stock_form.cleaned_data
        change = data['amount'] if data['action'] == 'in' else -data['amount']
        try:
            data['item'].adjust(change, request.user, data['note'])
            messages.success(request, 'Stock updated.')
            return redirect('inventory:stock')
        except ValidationError as e:
            stock_form.add_error(None, e)
    return render(request, 'operations/stock.html', {
        'items': Item.objects.all(), 'item_form': item_form, 'stock_form': stock_form,
        'movements': Movement.objects.select_related('item', 'user')[:30]})
