from datetime import timedelta
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from apps.accounts.forms import RegisterForm
from apps.accounts.models import User
from apps.billing.models import Payment
from apps.bookings.models import Booking
from apps.core.models import ContactMessage
from apps.notifications.services import notify
from apps.quotations.models import Quotation
from .forms import AssignForm, PriceForm


def is_manager(user):
    return user.is_superuser or user.role == User.Role.MANAGER


def manager_required(view):
    @wraps(view)
    @login_required
    def wrapped(request, *args, **kwargs):
        if not is_manager(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapped


def jobs_qs():
    return Booking.objects.select_related('service', 'customer').prefetch_related('cleaners')


@manager_required
def dashboard(request):
    today = timezone.localdate()
    live = jobs_qs().exclude(status='cancelled')
    done = Booking.objects.filter(status='completed')
    return render(request, 'operations/dashboard.html', {
        'stats': [('Waiting to be confirmed', Booking.objects.filter(status='pending').count()),
                  ('Visits today', live.filter(date=today).count()),
                  ('Quotes to price', Quotation.objects.filter(status='requested').count()),
                  ('Unread messages', ContactMessage.objects.filter(handled=False).count()),
                  ('Completed jobs', done.count()),
                  ('Completed work (KSh)', f"{done.aggregate(s=Sum('total'))['s'] or 0:,.0f}")],
        'bookings': live.filter(status='pending').order_by('-pk')})


@manager_required
def bookings(request):
    status = request.GET.get('status', '')
    qs = jobs_qs().order_by('-pk')  # newest booking first
    if status in Booking.Status.values:
        qs = qs.filter(status=status)
    return render(request, 'operations/bookings.html', {
        'bookings': qs[:100], 'statuses': Booking.Status.choices, 'status': status})


@manager_required
def schedule(request):
    try:
        start = parse_date(request.GET.get('from', '')) or timezone.localdate()
    except ValueError:
        start = timezone.localdate()
    start = max(min(start, start.replace(year=2100)), start.replace(year=2000))
    found = list(jobs_qs().exclude(status='cancelled')
                 .filter(date__range=(start, start + timedelta(days=6))).order_by('slot'))
    days = [(d, [b for b in found if b.date == d]) for d in (start + timedelta(days=i) for i in range(7))]
    return render(request, 'operations/schedule.html', {
        'days': days, 'previous': start - timedelta(days=7), 'next': start + timedelta(days=7)})


@manager_required
def booking(request, pk):
    job = get_object_or_404(jobs_qs(), pk=pk)
    form = AssignForm(request.POST or None, instance=job)
    if request.method == 'POST' and form.is_valid():
        job.actor = request.user
        form.save()
        messages.success(request, 'Team saved.')
        return redirect('operations:booking', pk=pk)
    return render(request, 'operations/booking.html', {
        'job': job, 'form': form,
        'moves': [(s, s.label) for s in Booking.Status if s in Booking.TRANSITIONS.get(job.status, ())]})


@manager_required
@require_POST
def stage(request, pk, stage):
    with transaction.atomic():
        job = get_object_or_404(Booking.objects.select_for_update(), pk=pk)
        if stage not in [s.value for s in job.next_stages]:
            messages.error(request, 'That update cannot be sent for this booking now.')
            return redirect('operations:booking', pk=pk)
        job.stage = stage
        job.save(update_fields=['stage'])
        text = f'Booking #{job.pk}: {job.get_stage_display().lower()}.'
        paid = Payment.objects.filter(invoice__booking=job, status='paid').exists()
        if stage in ('cleaned', 'delivering') and not paid:
            text += f' Please prepare to pay KSh {job.total:,.0f}.'
        notify([job.customer], text, reverse('bookings:mine'), request.user)
    messages.success(request, 'Customer updated.')
    return redirect('operations:booking', pk=pk)


@login_required
@require_POST
def move(request, pk, status):
    if is_manager(request.user):
        job, back = get_object_or_404(Booking, pk=pk), redirect('operations:booking', pk=pk)
    else:
        if request.user.role != User.Role.CLEANER or status not in ('in_progress', 'completed'):
            raise PermissionDenied
        job, back = get_object_or_404(request.user.jobs, pk=pk), redirect('operations:jobs')
    try:
        job.actor = request.user
        job.move_to(status)
        messages.success(request, f'Booking #{pk} updated.')
    except ValidationError as e:
        messages.error(request, e.messages[0])
    return back


@login_required
def jobs(request):
    if request.user.role != User.Role.CLEANER:
        raise PermissionDenied
    return render(request, 'operations/jobs.html', {
        'bookings': jobs_qs().prefetch_related('photos').filter(cleaners=request.user, status__in=('confirmed', 'in_progress'))
        .order_by('date', '-slot')})


@manager_required
def quotes(request):
    if request.method == 'POST':
        quote = get_object_or_404(Quotation, pk=request.POST.get('id') or 0, status__in=('requested', 'sent'))
        form = PriceForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                quote = get_object_or_404(Quotation.objects.select_for_update(), pk=quote.pk,
                                          status__in=('requested', 'sent'))
                quote.amount, quote.status, quote.actor = form.cleaned_data['amount'], 'sent', request.user
                quote.save(update_fields=['amount', 'status'])
            messages.success(request, f'Price sent for quotation #{quote.pk}.')
        else:
            messages.error(request, 'Enter an amount of at least 1.')
        return redirect('operations:quotes')
    return render(request, 'operations/quotes.html', {
        'quotes': Quotation.objects.select_related('service', 'customer')[:100]})


@manager_required
def inbox(request):
    if request.method == 'POST':
        ContactMessage.objects.filter(pk=request.POST.get('id') or 0).update(handled=True)
        return redirect('operations:inbox')
    return render(request, 'operations/inbox.html', {'items': ContactMessage.objects.order_by('handled', '-created')[:100]})


@manager_required
def team(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        cleaner = form.save(commit=False)
        cleaner.role = User.Role.CLEANER
        cleaner.save()
        messages.success(request, 'Cleaner account created.')
        return redirect('operations:team')
    return render(request, 'operations/team.html', {
        'form': form, 'cleaners': User.objects.filter(role=User.Role.CLEANER)})
