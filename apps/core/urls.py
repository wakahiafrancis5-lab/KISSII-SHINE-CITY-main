from django.urls import path
from . import views

app_name = 'core'
urlpatterns = [
    path('', views.home, name='home'),
    path('services/<slug:slug>/', views.service_detail, name='service'),
    path('contact/', views.contact, name='contact'),
] + [path(f'{n}/', views.page, {'name': n}, name=n)
     for n in ('services', 'pricing', 'about', 'gallery', 'testimonials', 'faq')]
