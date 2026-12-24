from django.urls import path
from . import chat, photos, reviews, views

app_name = 'bookings'
urlpatterns = [
    path('book/<slug:slug>/', views.book, name='book'),
    path('account/', views.mine, name='mine'),
    path('account/bookings/<int:pk>/cancel/', views.cancel, name='cancel'),
    path('jobs/<int:pk>/photos/', photos.upload, name='photo_upload'),
    path('photos/<int:pk>/', photos.show, name='photo'),
    path('account/bookings/<int:pk>/review/', reviews.add, name='review'),
    path('staff/reviews/', reviews.manage, name='reviews'),
    path('bookings/<int:pk>/messages/', chat.thread, name='thread'),
]
