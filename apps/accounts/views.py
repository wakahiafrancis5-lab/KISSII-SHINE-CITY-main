from django.contrib.auth import login
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import RegisterForm


def register(request):
    if request.user.is_authenticated:
        return redirect('bookings:mine')
    form = RegisterForm(request.POST or None)
    target = request.POST.get('next') or request.GET.get('next', '')
    if form.is_valid():
        login(request, form.save())
        safe = url_has_allowed_host_and_scheme(target, {request.get_host()}, request.is_secure())
        return redirect(target if safe else 'bookings:mine')
    return render(request, 'accounts/form.html', {'form': form, 'title': 'Create account', 'next': target})
