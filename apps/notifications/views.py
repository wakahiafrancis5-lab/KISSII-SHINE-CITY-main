from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache


@never_cache
def feed(request):
    """Polled by static/js/live.js. Only ever returns the signed-in user's own notifications."""
    if not request.user.is_authenticated:
        return JsonResponse({}, status=403)
    try:
        after = max(int(request.GET.get('after', 0)), 0)
    except ValueError:
        after = 0
    mine = request.user.notifications
    new = list(mine.filter(pk__gt=after).values('pk', 'text', 'url')[:5]) if after < 2**62 else []
    return JsonResponse({
        'unread': mine.filter(read=False).count(),
        'last': new[0]['pk'] if new else after,
        'items': new})


@login_required
def inbox(request):
    items = list(request.user.notifications.all()[:50])
    request.user.notifications.filter(pk__in=[n.pk for n in items], read=False).update(read=True)
    return render(request, 'notifications/list.html', {'items': items})
