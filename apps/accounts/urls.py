from django.contrib.auth import views as auth
from django.conf import settings
from django.urls import path, reverse_lazy
from . import views
from .security import LoginForm

app_name = 'accounts'
urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', auth.LoginView.as_view(template_name='accounts/form.html', authentication_form=LoginForm,
                                          extra_context={'title': 'Log in', 'can_reset': settings.PASSWORD_RESET_ENABLED}), name='login'),
    path('logout/', auth.LogoutView.as_view(), name='logout'),
]

if settings.PASSWORD_RESET_ENABLED:
    urlpatterns += [
        path('password-reset/', auth.PasswordResetView.as_view(
            template_name='accounts/reset.html', email_template_name='accounts/reset_email.txt',
            success_url=reverse_lazy('accounts:password_reset_done')), name='password_reset'),
        path('password-reset/sent/', auth.PasswordResetDoneView.as_view(
            template_name='accounts/reset.html', extra_context={'sent': True}), name='password_reset_done'),
        path('password-reset/<uidb64>/<token>/', auth.PasswordResetConfirmView.as_view(
            template_name='accounts/reset.html', extra_context={'choosing': True},
            success_url=reverse_lazy('accounts:password_reset_complete')), name='password_reset_confirm'),
        path('password-reset/complete/', auth.PasswordResetCompleteView.as_view(
            template_name='accounts/reset.html', extra_context={'complete': True}), name='password_reset_complete'),
    ]
