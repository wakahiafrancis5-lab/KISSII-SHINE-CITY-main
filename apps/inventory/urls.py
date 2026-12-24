from django.urls import path
from . import views

app_name = 'inventory'
urlpatterns = [path('staff/stock/', views.stock, name='stock')]
