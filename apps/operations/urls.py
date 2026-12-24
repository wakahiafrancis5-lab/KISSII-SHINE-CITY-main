from django.urls import path
from . import views

app_name = 'operations'
urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('bookings/', views.bookings, name='bookings'),
    path('bookings/<int:pk>/', views.booking, name='booking'),
    path('bookings/<int:pk>/move/<str:status>/', views.move, name='move'),
    path('bookings/<int:pk>/stage/<str:stage>/', views.stage, name='stage'),
    path('schedule/', views.schedule, name='schedule'),
    path('quotes/', views.quotes, name='quotes'),
    path('messages/', views.inbox, name='inbox'),
    path('team/', views.team, name='team'),
    path('jobs/', views.jobs, name='jobs'),
]
