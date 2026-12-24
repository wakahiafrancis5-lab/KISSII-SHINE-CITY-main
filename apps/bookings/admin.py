from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from .models import Booking


def mover(status):
    @admin.action(description=f'Mark as {status.label.lower()}', permissions=['change'])
    def action(modeladmin, request, queryset):
        for booking in queryset:
            try:
                booking.move_to(status)
                modeladmin.log_change(request, booking, f'Status changed to {status}')
            except ValidationError as e:
                modeladmin.message_user(request, f'#{booking.pk}: {e.messages[0]}', messages.ERROR)
    action.__name__ = f'mark_{status}'
    return action


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'service', 'option_name', 'date', 'slot', 'total', 'status')
    list_filter = ('status', 'date', 'service')
    readonly_fields = ('customer', 'service', 'option_name', 'quantity', 'area', 'total', 'status', 'created')
    filter_horizontal = ('cleaners',)
    actions = [mover(s) for s in Booking.Status if s != Booking.Status.PENDING]

    def has_add_permission(self, request):
        return False
