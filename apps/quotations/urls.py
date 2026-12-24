from django.urls import path
from apps.bookings import chat
from . import views

app_name = 'quotations'
urlpatterns = [
    path('quote/<slug:slug>/', views.request_quote, name='request'),
    path('account/quotes/<int:pk>/accept/', views.accept, name='accept'),
    path('account/quotes/<int:pk>/decline/', views.decline, name='decline'),
    path('quotes/<int:pk>/photo/', views.photo, name='photo'),
    path('quotes/<int:pk>/messages/', chat.quote_thread, name='thread'),
]
