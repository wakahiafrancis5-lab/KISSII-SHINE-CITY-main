"""Message threads on bookings and quotations, between the customer and the company's managers."""
from django import forms
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from apps.notifications.services import managers, notify
from apps.operations.views import is_manager
from apps.quotations.models import Quotation, QuotationMessage
from .models import Booking, BookingMessage


class MessageForm(forms.ModelForm):
    class Meta:
        model = BookingMessage
        fields = ['text']
        labels = {'text': 'Your message'}
        widgets = {'text': forms.Textarea(attrs={'rows': 3})}


class QuoteMessageForm(MessageForm):
    class Meta(MessageForm.Meta):
        model = QuotationMessage


def _thread(request, item, url, about, form_class, **page):
    """Shared by both kinds of thread. `item` is a booking or a quotation."""
    staff = is_manager(request.user)
    if not staff and request.user.pk != item.customer_id:
        raise Http404
    request.user.notifications.filter(url=url, read=False).update(read=True)
    form = form_class(request.POST or None)
    word = 'price request' if about == 'quotation' else about
    if form.is_valid():
        setattr(form.instance, about, item)
        form.instance.sender = request.user
        form.save()
        if request.user.pk == item.customer_id:
            name = request.user.first_name or request.user.username
            notify(managers(), f'{name} sent a message about {word} #{item.pk}.', url, request.user)
        else:
            notify([item.customer], f'New reply about {word} #{item.pk}.', url, request.user)
        return redirect(url)
    return render(request, 'bookings/thread.html', {
        'item': item, 'form': form, 'staff': staff, 'about': word,
        'thread': item.messages.select_related('sender'), **page})


@login_required
def thread(request, pk):
    job = get_object_or_404(Booking.objects.select_related('service', 'customer'), pk=pk)
    return _thread(request, job, reverse('bookings:thread', args=[pk]), 'booking', MessageForm,
                   summary=f'{job.service.name}, {job.date:%a %d %b %Y}.',
                   back=reverse('operations:booking', args=[pk]), back_label='Back to booking')


@login_required
def quote_thread(request, pk):
    quote = get_object_or_404(Quotation.objects.select_related('service', 'customer'), pk=pk)
    return _thread(request, quote, reverse('quotations:thread', args=[pk]), 'quotation', QuoteMessageForm,
                   summary=f'{quote.service.name}: {quote.details}',
                   back=reverse('operations:quotes'), back_label='Back to price requests')
