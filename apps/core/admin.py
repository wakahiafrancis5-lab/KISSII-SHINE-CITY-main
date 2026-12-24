from django.contrib import admin
from .models import SiteSettings


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()
from .models import FAQ, ContactMessage, GalleryItem, Testimonial


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'order', 'is_published')
    list_editable = ('order', 'is_published')


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_published', 'created')


@admin.register(GalleryItem)
class GalleryAdmin(admin.ModelAdmin):
    list_display = ('caption', 'service', 'is_approved')
    list_filter = ('is_approved', 'service')


@admin.register(ContactMessage)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'handled', 'created')
    list_editable = ('handled',)
    list_filter = ('handled',)
    readonly_fields = ('name', 'phone', 'email', 'message', 'created')
