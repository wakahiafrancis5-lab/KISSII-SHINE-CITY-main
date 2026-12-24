from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.services.models import Service
from .forms import BookingForm
from .models import Booking


@login_required
@transaction.atomic
def book(request, slug):
    service = get_object_or_404(Service, slug=slug, is_active=True)
    form = BookingForm(request.POST or None, service=service)
    options = form.fields['option'].queryset
    if not options.exists():
        return redirect('quotations:request', slug=slug)
    if form.is_valid():
        option, qty = form.cleaned_data['option'], form.cleaned_data['quantity']
        booking = form.save(commit=False)
        booking.customer, booking.service = request.user, service
        booking.option_name, booking.quantity = option.name, qty
        booking.area, booking.total = form.cleaned_data['area'], form.cleaned_data['total']
        booking.actor = request.user
        booking.save()
        messages.success(request, 'Asante! We got your booking. We will confirm soon.')
        return redirect('bookings:mine')
    return render(request, 'bookings/book.html', {
        'form': form, 'service': service, 'prices': {str(o.pk): {'price': float(o.price), 'sqm': o.per_sqm} for o in options}})


@login_required
def mine(request):
    return render(request, 'bookings/mine.html', {
        'bookings': request.user.bookings.select_related('service', 'review').prefetch_related('photos'),
        'quotations': request.user.quotations.select_related('service')})


@login_required
@require_POST
def cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk, customer=request.user)
    if Booking.objects.filter(pk=pk, invoice__payments__status='paid').exists():
        messages.error(request, 'This booking is paid. Please contact us to cancel it.')
        return redirect('bookings:mine')
    try:
        booking.actor = request.user
        booking.move_to('cancelled')
        messages.success(request, 'Booking cancelled.')
    except ValidationError as e:
        messages.error(request, e.messages[0])
    return redirect('bookings:mine')
