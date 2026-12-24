from .models import SiteSettings


def business(request):
    return {'business': SiteSettings.objects.filter(pk=1).first() or SiteSettings()}
