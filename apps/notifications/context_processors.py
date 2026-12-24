def notifications(request):
    if not request.user.is_authenticated:
        return {}
    mine = request.user.notifications
    return {'unread_count': lambda: mine.filter(read=False).count(),
            'last_notification': lambda: mine.values_list('pk', flat=True).first() or 0}
