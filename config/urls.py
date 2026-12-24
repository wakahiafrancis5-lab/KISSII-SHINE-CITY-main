from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [path('admin/', admin.site.urls), path('', include('apps.core.urls')),
               path('', include('apps.bookings.urls')), path('staff/', include('apps.operations.urls')), path('', include('apps.quotations.urls')),
               path('', include('apps.billing.urls')),
               path('', include('apps.inventory.urls')),
               path('account/', include('apps.accounts.urls')),
               path('notifications/', include('apps.notifications.urls'))]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
