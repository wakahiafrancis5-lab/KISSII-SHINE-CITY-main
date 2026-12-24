from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from PIL import Image

from apps.bookings.forms import VisitForm
from apps.bookings.photos import clean_copy, is_manager
from apps.services.models import Service
from .forms import QuotationForm
from .models import Quotation


@login_required
def request_quote(request, slug):
    service = get_object_or_404(Service, slug=slug, is_active=True)
    form = QuotationForm(request.POST or None, request.FILES or None, service=service)
    if form.is_valid():
        try:
            photo = clean_copy(form.cleaned_data['photo'])
        except (OSError, ValueError, Image.DecompressionBombError):
            form.add_error('photo', 'That file could not be read as a photo.')
        else:
            quote = form.save(commit=False)
            quote.customer, quote.service, quote.photo = request.user, service, photo
            quote.save()
            messages.success(request, 'Asante! We got your request. Your price will show here.')
            return redirect('bookings:mine')
    return render(request, 'quotations/request.html', {'form': form, 'service': service})


@login_required
@transaction.atomic
def accept(request, pk):
    quote = get_object_or_404(Quotation.objects.select_for_update(), pk=pk, customer=request.user, status='sent')
    if request.method == 'POST' and request.POST.get('seen') != str(quote.amount):
        messages.error(request, 'The price changed. Please check the new price before accepting.')
        return redirect('quotations:accept', pk=pk)
    form = VisitForm(request.POST or None)
    if form.is_valid():
        booking = form.save(commit=False)
        booking.customer, booking.service, booking.total = request.user, quote.service, quote.amount
        booking.actor = quote.actor = request.user
        booking.save()
        quote.status, quote.booking = 'accepted', booking
        quote.save(update_fields=['status', 'booking'])
        messages.success(request, 'Asante! Your visit is booked.')
        return redirect('bookings:mine')
    return render(request, 'quotations/accept.html', {'form': form, 'quote': quote})


@login_required
@require_POST
@transaction.atomic
def decline(request, pk):
    quote = get_object_or_404(Quotation.objects.select_for_update(), pk=pk, customer=request.user)
    if quote.status == 'sent':
        quote.status, quote.actor = 'declined', request.user
        quote.save(update_fields=['status'])
        messages.success(request, 'You said no to this price.')
    return redirect('bookings:mine')


@login_required
def photo(request, pk):
    """Private: only the customer who sent it and the managers."""
    quote = get_object_or_404(Quotation, pk=pk)
    if not quote.photo or not (request.user.pk == quote.customer_id or is_manager(request.user)):
        raise Http404
    response = FileResponse(quote.photo.open('rb'), content_type='image/jpeg')
    response['Cache-Control'] = 'private, max-age=3600'
    return response
