from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from dashboard.permissions import HasAdminAccessPermission
from accounts.models import UserType
from django.contrib.auth import get_user_model
from django.utils import timezone
from order.models import OrderModel, OrderStatusType
from shop.models import ProductModel, ProductStatusType

User = get_user_model()


class AdminDashboardHomeView(LoginRequiredMixin, HasAdminAccessPermission, TemplateView):
    template_name = "dashboard/admin/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()  # تعریف صحیح زمان فعلی

        # -------------------------------
        # کاربران
        # -------------------------------
        context["total_users"] = User.objects.filter(is_superuser=False).count()

        # -------------------------------
        # سفارش‌ها امروز
        # -------------------------------
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timezone.timedelta(days=1)

        today_orders = OrderModel.objects.filter(
            status__in=[OrderStatusType.success.value, OrderStatusType.shipped.value],
            created_date__gte=today_start,
            created_date__lt=today_end
        )
        context["today_orders"] = today_orders.count()

        # -------------------------------
        # درآمد امروز
        # -------------------------------
        today_revenue = sum(order.get_price() for order in today_orders)
        context["today_revenue"] = round(today_revenue)

        # -------------------------------
        # درآمد ماهانه
        # -------------------------------
        first_day_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if now.month == 12:
            first_day_next_month = first_day_of_month.replace(year=now.year+1, month=1)
        else:
            first_day_next_month = first_day_of_month.replace(month=now.month+1)

        current_month_orders = OrderModel.objects.filter(
            status__in=[OrderStatusType.success.value, OrderStatusType.shipped.value],
            created_date__gte=first_day_of_month,
            created_date__lt=first_day_next_month
        )
        monthly_revenue = sum(order.get_price() for order in current_month_orders)
        context["monthly_revenue"] = round(monthly_revenue)

        context["active_products"] = ProductModel.objects.filter(
            status=ProductStatusType.PUBLISH.value
        ).count()
        
        recent_orders = OrderModel.objects.filter(
            status=OrderStatusType.success.value  
        ).order_by('-created_date')[:5]

        context["recent_orders"] = recent_orders

        new_users = User.objects.filter(is_superuser=False).order_by('-created_date')[:5]

        context['new_users'] = new_users

        return context

