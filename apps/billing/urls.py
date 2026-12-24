from django.urls import path
from . import reports, views

app_name = 'billing'
urlpatterns = [
    path('staff/expenses/', views.expenses, name='expenses'),
    path('staff/reports/', reports.reports, name='reports'),
    path('account/bookings/<int:pk>/invoice/', views.invoice, name='invoice'),
    path('account/bookings/<int:pk>/invoice.pdf', views.invoice_pdf, name='invoice_pdf'),
    path('account/bookings/<int:pk>/receipt.pdf', views.receipt_pdf, name='receipt_pdf'),
    path('account/bookings/<int:pk>/cash/', views.cash, name='cash'),
    path('account/payments/<int:pk>/phone/', views.prompt, name='prompt'),
]
