from django.contrib.auth.backends import ModelBackend
from accounts.models import User

class PhoneNumberBackend(ModelBackend):
    """
    Custom authentication backend that uses phone number instead of username.
    """
    def authenticate(self, request, phone_number=None, password=None, **kwargs):
        try:
            user = User.objects.get(phone_number=phone_number)
        except User.DoesNotExist:
            return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
