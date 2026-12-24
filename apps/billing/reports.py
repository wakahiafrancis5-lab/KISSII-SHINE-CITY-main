from django.db.models import Count, Sum
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_date

from apps.bookings.models import Booking
from apps.operations.views import manager_required
from .models import Expense, Invoice, Payment


def _date(text, default):
    try:
        return parse_date(text or '') or default
    except ValueError:
        return default


def _total(qs, field='amount'):
    return qs.aggregate(s=Sum(field))['s'] or 0


@manager_required
def reports(request):
    today = timezone.localdate()
    start = _date(request.GET.get('from'), today.replace(day=1))
    end = _date(request.GET.get('to'), today)
    paid = Payment.objects.filter(status='paid', paid_at__date__range=(start, end))
    spent = Expense.objects.filter(date__range=(start, end))
    cash = _total(paid.filter(method='cash'))
    done = Booking.objects.filter(status='completed', date__range=(start, end))
    unpaid = Booking.objects.filter(status__in=Invoice.BILLABLE).exclude(invoice__payments__status='paid')
    labels = dict(Expense.Category.choices)
    return render(request, 'operations/reports.html', {
        'start': start, 'end': end,
        'stats': [('Cash received', cash), ('Expenses', _total(spent)),
                  ('Cash minus expenses', cash - _total(spent)),
                  ('M-Pesa test (not real money)', _total(paid.filter(method='mpesa_test')))],
        'unpaid': _total(unpaid, 'total'),
        'services': done.values('service__name').annotate(jobs=Count('id'), value=Sum('total')).order_by('-value'),
        'categories': [(labels[r['category']], r['value']) for r in
                       spent.values('category').annotate(value=Sum('amount')).order_by('-value')]})
