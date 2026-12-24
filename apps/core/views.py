from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from apps.services.models import Service
from .forms import ContactForm
from .models import FAQ, GalleryItem, Testimonial


def active_services():
    return Service.objects.filter(is_active=True).prefetch_related('options')


def home(request):
    return render(request, 'core/home.html', {
        'services': active_services(),
        'faqs': FAQ.objects.filter(is_published=True)[:3],
        'testimonials': Testimonial.objects.filter(is_published=True)[:3]})


def page(request, name):
    context = {
        'services': active_services(),
        'faqs': FAQ.objects.filter(is_published=True),
        'testimonials': Testimonial.objects.filter(is_published=True),
        'items': GalleryItem.objects.filter(is_approved=True).select_related('service')}
    return render(request, f'core/{name}.html', context)


def service_detail(request, slug):
    service = get_object_or_404(active_services(), slug=slug)
    return render(request, 'core/service.html', {
        'service': service, 'items': service.galleryitem_set.filter(is_approved=True)})


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Message received.')
        return redirect('core:contact')
    return render(request, 'core/contact.html', {'form': form})
