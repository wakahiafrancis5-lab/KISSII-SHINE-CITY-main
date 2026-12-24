from django.contrib import admin
from .models import Quotation


@admin.register(Quotation)
class QuotationAdmin(admin.ModelAdmin):
    """To price a request: enter the amount and set status to Priced."""
    list_display = ('id', 'customer', 'service', 'amount', 'status', 'created')
    list_filter = ('status',)
    readonly_fields = ('customer', 'service', 'car_type', 'length', 'width', 'weight', 'details', 'booking', 'created')
    exclude = ('photo',)  # private: viewed on the staff Quotations page

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        if obj and obj.status in ('accepted', 'declined'):
            return False
        return super().has_change_permission(request, obj)

    def formfield_for_choice_field(self, db_field, request, **kwargs):
        if db_field.name == 'status':
            kwargs['choices'] = [c for c in Quotation.Status.choices if c[0] in ('requested', 'sent')]
        return super().formfield_for_choice_field(db_field, request, **kwargs)
