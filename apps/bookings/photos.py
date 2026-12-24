
"""Private job photos: seen only by the customer, the managers and the assigned cleaners."""
from io import BytesIO

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST
from PIL import Image, ImageOps

from apps.accounts.models import User
from apps.notifications.services import managers, notify_booking
from .models import Booking, JobPhoto

MAX_BYTES = 8 * 1024 * 1024
MAX_PHOTOS = 12


class PhotoForm(forms.Form):
    kind = forms.ChoiceField(choices=JobPhoto.Kind.choices)
    image = forms.ImageField()

    def clean_image(self):
        image = self.cleaned_data['image']
        if image.size > MAX_BYTES:
            raise forms.ValidationError('The photo must be 8 MB or smaller.')
        return image


def clean_copy(upload):
    """Resize and re-save, which also drops the phone's location data."""
    upload.seek(0)
    picture = ImageOps.exif_transpose(Image.open(upload)).convert('RGB')
    picture.thumbnail((1600, 1600))
    out = BytesIO()
    picture.save(out, 'JPEG', quality=85)
    return ContentFile(out.getvalue(), name='photo.jpg')


def is_manager(user):
    return user.is_superuser or user.role == User.Role.MANAGER


def is_assigned(user, booking):
    return user.role == User.Role.CLEANER and booking.cleaners.filter(pk=user.pk).exists()


@login_required
@require_POST
def upload(request, pk):
    job = get_object_or_404(Booking, pk=pk)
    user = request.user
    if is_manager(user):
        back, open_for = reverse('operations:booking', args=[pk]), ('confirmed', 'in_progress', 'completed')
    elif is_assigned(user, job):
        back, open_for = reverse('operations:jobs'), ('confirmed', 'in_progress')
    else:
        raise Http404
    form = PhotoForm(request.POST, request.FILES)
    if job.status not in open_for:
        messages.error(request, 'Photos cannot be added to this booking now.')
    elif job.photos.count() >= MAX_PHOTOS:
        messages.error(request, f'A booking can have at most {MAX_PHOTOS} photos.')
    elif not form.is_valid():
        messages.error(request, ' '.join(e for errors in form.errors.values() for e in errors))
    else:
        try:
            image = clean_copy(form.cleaned_data['image'])
        except (OSError, ValueError, Image.DecompressionBombError):
            messages.error(request, 'That file could not be read as a photo.')
        else:
            JobPhoto.objects.create(booking=job, kind=form.cleaned_data['kind'], image=image)
            text = f'New photos for booking #{job.pk}.'
            people = [u for u in (job.customer, *managers())
                      if not u.notifications.filter(text=text, read=False).exists()]
            notify_booking(people, job, text, user)
            messages.success(request, 'Photo added.')
    return redirect(back)


@login_required
def show(request, pk):
    photo = get_object_or_404(JobPhoto.objects.select_related('booking'), pk=pk)
    job, user = photo.booking, request.user
    if not (user.pk == job.customer_id or is_manager(user) or is_assigned(user, job)):
        raise Http404
    response = FileResponse(photo.image.open('rb'), content_type='image/jpeg')
    response['Cache-Control'] = 'private, max-age=3600'
    return response
