
"""Customers review completed jobs; a manager chooses which comments go on the website."""
from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.core.models import Testimonial
from apps.notifications.services import managers, notify
from apps.operations.views import manager_required
from .models import Booking, Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']


@login_required
@require_POST
def add(request, pk):
    job = get_object_or_404(Booking, pk=pk, customer=request.user, status='completed')
    form = ReviewForm(request.POST)
    if Review.objects.filter(booking=job).exists():
        messages.error(request, 'You have already reviewed this booking.')
    elif not form.is_valid():
        messages.error(request, 'Choose a rating from 1 to 5 and keep the comment under 500 characters.')
    else:
        _, created = Review.objects.get_or_create(booking=job, defaults=form.cleaned_data)
        if created:
            notify(managers(), f'New review for booking #{job.pk}.', reverse('bookings:reviews'), request.user)
            messages.success(request, 'Thank you for your review.')
    return redirect('bookings:mine')


@manager_required
def manage(request):
    if request.method == 'POST':
        with transaction.atomic():
            review = get_object_or_404(Review.objects.select_for_update(), pk=request.POST.get('id') or 0)
            if review.testimonial_id:
                Testimonial.objects.filter(pk=review.testimonial_id).delete()
                messages.success(request, 'Removed from the website.')
            elif review.comment:
                user = review.booking.customer
                review.testimonial = Testimonial.objects.create(
                    name=user.first_name or 'Customer', quote=review.comment, is_published=True)
                review.save(update_fields=['testimonial'])
                messages.success(request, 'Published on the website.')
        return redirect('bookings:reviews')
    return render(request, 'bookings/reviews.html', {
        'reviews': Review.objects.select_related('booking__customer', 'booking__service', 'testimonial')[:100]})
