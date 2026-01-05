from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from dashboard.permissions import HasCustomerAccessPermission
from accounts.models import User
from order.models import OrderModel,OrderStatusType
from django.db import models  


class CustomerDashboardHomeView(LoginRequiredMixin, HasCustomerAccessPermission, TemplateView):
    template_name = "dashboard/customer/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        current_user = self.request.user 
        profile = getattr(self.request.user, "user_profile", None)
        context['customer_name'] = profile.get_fullname() 
        context['total_orders'] = OrderModel.objects.filter(user=self.request.user).count()
        context['pending_orders'] = OrderModel.objects.filter(
            user=current_user, 
            status=OrderStatusType.success.value
        ).count()
        total_purchase = OrderModel.objects.filter(user=current_user).aggregate(
            total=models.Sum('total_price')
        )['total'] or 0
        context['total_purchase'] = total_purchase
        context['latest_orders'] = OrderModel.objects.filter(user=current_user).order_by('-created_date')[:5]
        
        return context