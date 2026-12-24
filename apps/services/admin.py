from django.contrib import admin
from .models import Service, ServiceOption


class OptionInline(admin.TabularInline):
    model = ServiceOption
    extra = 1


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    inlines = [OptionInline]
    list_display = ('name', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    prepopulated_fields = {'slug': ('name',)}
