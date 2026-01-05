from django.contrib.auth import views as auth_views
from .forms import PhoneNumberAuthenticationForm
from django.views.generic import TemplateView


class LoginView(auth_views.LoginView):
    template_name = "accounts/login.html"
    form_class = PhoneNumberAuthenticationForm  # ⚡ use class, NOT instance
    redirect_authenticated_user = True

class RegisterView(TemplateView):
    template_name = "accounts/register.html"
