from django.contrib import admin

from .models import Invoice, Payment


class ReadOnlyAdmin(admin.ModelAdmin):
    """Money records are made by the app, never edited by hand."""

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Invoice)
class InvoiceAdmin(ReadOnlyAdmin):
    list_display = ('number', 'booking', 'amount', 'created')


@admin.register(Payment)
class PaymentAdmin(ReadOnlyAdmin):
    list_display = ('invoice', 'method', 'status', 'amount', 'created')
    list_filter = ('method', 'status')
