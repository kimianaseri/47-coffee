from django.contrib.auth.mixins import UserPassesTestMixin
from accounts.models import UserType


class HasCustomerAccessPermission(UserPassesTestMixin):

    def test_func(self):
        if self.request.user.is_authenticated:
            return self.request.user.type == UserType.CUSTOMER.value
        return False
    

class HasAdminAccessPermission(UserPassesTestMixin):

    def test_func(self):
        user = self.request.user
        if not user.is_authenticated:
            return False
        # allow superusers or type=ADMIN
        return user.is_superuser or user.type == UserType.ADMIN.value