from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.bookings.models import Booking
from apps.core.models import SiteSettings
from apps.operations.views import is_manager, manager_required
from . import pdf, services
from .forms import ExpenseForm, PhoneForm
from .models import Expense, Invoice, Payment


def _invoice(request, pk):
    """Invoice for a booking the user may see; anything else is a 404."""
    bookings = Booking.objects.all() if is_manager(request.user) else request.user.bookings
    invoice = services.invoice_for(get_object_or_404(bookings, pk=pk))
    if not invoice:
        raise Http404('No invoice until the booking is confirmed.')
    return invoice


@login_required
def invoice(request, pk):
    inv = _invoice(request, pk)
    mine = inv.booking.customer_id == request.user.pk
    form = PhoneForm(request.POST or None)
    if request.method == 'POST':
        if not (mine and settings.MPESA_SIMULATE):
            raise Http404
        if form.is_valid():
            try:
                payment = services.start_mpesa(inv, form.cleaned_data['phone'])
                return redirect('billing:prompt', pk=payment.pk)
            except ValidationError as e:
                messages.error(request, e.messages[0])
                return redirect('billing:invoice', pk=pk)
    return render(request, 'billing/invoice.html', {
        'invoice': inv, 'job': inv.booking, 'form': form, 'paid': inv.payment,
        'can_pay': mine and settings.MPESA_SIMULATE and inv.payable,
        'can_record_cash': is_manager(request.user) and inv.payable})


@login_required
def prompt(request, pk):
    """Stands in for the PIN prompt on the customer's phone."""
    if not settings.MPESA_SIMULATE:
        raise Http404
    payment = get_object_or_404(Payment, pk=pk, status='pending', method='mpesa_test',
                                invoice__booking__customer=request.user)
    if request.method == 'POST':
        approved = request.POST.get('decision') == 'approve'
        try:
            services.finish_mpesa(payment, approved)
            if approved:
                messages.success(request, 'Test payment successful. No money was moved.')
            else:
                messages.error(request, 'Test payment declined.')
        except ValidationError as e:
            messages.error(request, e.messages[0])
        return redirect('billing:invoice', pk=payment.invoice.booking_id)
    return render(request, 'billing/prompt.html', {'payment': payment})


@manager_required
@require_POST
def cash(request, pk):
    try:
        services.record_cash(_invoice(request, pk), request.user)
        messages.success(request, 'Cash payment recorded.')
    except ValidationError as e:
        messages.error(request, e.messages[0])
    return redirect('billing:invoice', pk=pk)


def _pdf(invoice, receipt=None):
    name = receipt.receipt_number if receipt else invoice.number
    response = HttpResponse(pdf.render(invoice, SiteSettings.objects.first() or SiteSettings(), receipt),
                            content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{name}.pdf"'
    return response


@login_required
def invoice_pdf(request, pk):
    return _pdf(_invoice(request, pk))


@login_required
def receipt_pdf(request, pk):
    inv = _invoice(request, pk)
    if not inv.payment:
        raise Http404
    return _pdf(inv, inv.payment)


@manager_required
def expenses(request):
    form = ExpenseForm(request.POST or None)
    if form.is_valid():
        form.instance.recorded_by = request.user
        form.save()
        messages.success(request, 'Expense recorded.')
        return redirect('billing:expenses')
    return render(request, 'operations/expenses.html', {
        'form': form, 'items': Expense.objects.select_related('recorded_by')[:100]})
