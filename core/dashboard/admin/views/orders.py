from django.views.generic import UpdateView,DeleteView,CreateView,ListView,DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from dashboard.permissions import HasAdminAccessPermission
from django.http import JsonResponse,HttpResponse
from dashboard.admin.forms import *
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import FieldError
from order.models import OrderModel,OrderStatusType
from django.db.models import Q
from django.utils import timezone
from django.db.models import Count,Sum
from django.template.loader import render_to_string
from weasyprint import HTML
from django.views import View
from django.shortcuts import get_object_or_404
import jdatetime
from django.utils.timezone import localtime



class AdminOrderListView(LoginRequiredMixin, HasAdminAccessPermission, ListView):
    template_name = "dashboard/admin/orders/order-list.html"
    paginate_by = 10
    
    def get_paginate_by(self, queryset):
        return self.request.GET.get('page_size',self.paginate_by)

    def get_queryset(self):
        queryset = OrderModel.objects.all()
        if search_q := self.request.GET.get("q"):
            queryset = queryset.filter(
                Q(id__icontains=search_q) |
                Q(user__user_profile__first_name__icontains=search_q) |
                Q(user__user_profile__last_name__icontains=search_q) |
                Q(user__user_profile__phone_number__icontains=search_q) |
                Q(order_items__variant__product__title__icontains=search_q)  # اگر فیلد واقعی محصول title است
            ).distinct()

        if status := self.request.GET.get("status"):
            queryset = queryset.filter(status=status)
        if order_by := self.request.GET.get("order_by"):
            try:
                queryset = queryset.order_by(order_by)
            except FieldError:
                pass
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now()
        start_of_this_month = today.replace(day=1)
        start_of_last_month = (start_of_this_month - timezone.timedelta(days=1)).replace(day=1)
        end_of_last_month = start_of_this_month - timezone.timedelta(seconds=1)

        # کل سفارشات
        total_orders = OrderModel.objects.count()

        # تعداد سفارش‌های ماه قبل
        last_month_orders = OrderModel.objects.filter(
            created_date__gte=start_of_last_month,
            created_date__lte=end_of_last_month
        ).count()

        # درصد تغییر نسبت به ماه قبل
        if last_month_orders > 0:
            change_percent = ((total_orders - last_month_orders) / last_month_orders) * 100
        else:
            change_percent = 0

        pending_orders = OrderModel.objects.filter(status=OrderStatusType.pending.value).count()
        shipped_orders = OrderModel.objects.filter(status=OrderStatusType.shipped.value).count()

        sales_this_month = OrderModel.objects.filter(
            created_date__gte=start_of_this_month
        ).filter(
            Q(status=OrderStatusType.shipped.value) | Q(status=OrderStatusType.success.value)
        ).aggregate(total_sales=Sum('total_price'))['total_sales'] or 0

        sales_in_million = round(sales_this_month / 1_000_000, 1)


        context["total_items"] = self.get_queryset().count()  
        context["status_types"] = OrderStatusType.choices
        context['total_orders'] = total_orders
        context['change_percent'] = round(change_percent, 1)
        context['pending_orders'] = pending_orders
        context['shipped_orders'] = shipped_orders
        context['sales_this_month'] = sales_in_million
        return context
    
class AdminOrderDetailView(LoginRequiredMixin, HasAdminAccessPermission, DetailView):
    template_name = "dashboard/admin/orders/order-detail.html"

    def get_queryset(self):
        return OrderModel.objects.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        order = self.get_object()
        
        # تبدیل تاریخ عضویت کاربر به شمسی
        join_date = localtime(order.user.created_date)
        join_date_jalali = jdatetime.datetime.fromgregorian(
            year=join_date.year,
            month=join_date.month,
            day=join_date.day
        ).strftime("%B %Y")
        context["join_date_jalali"] = join_date_jalali
        
        
        return context
    
class AdminOrderInvoiceView(LoginRequiredMixin, HasAdminAccessPermission, DetailView):
    template_name = "dashboard/admin/orders/order-invoice.html"

    def get_queryset(self):
        return OrderModel.objects.filter(status=OrderStatusType.success.value)

class AdminOrderInvoicePDFView(LoginRequiredMixin, HasAdminAccessPermission, View):
    def get(self, request, pk, *args, **kwargs):
        order = get_object_or_404(OrderModel, pk=pk)

        html_string = render_to_string(
            'dashboard/admin/orders/order-invoice.html',
            {'object': order}
        )
        pdf_file = HTML(string=html_string).write_pdf()

        response = HttpResponse(pdf_file, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="Invoice-{order.id}.pdf"'
        return response


class OrderShipView(LoginRequiredMixin, View):
    def post(self, request, pk):
        order = get_object_or_404(OrderModel, pk=pk)

        order.status = OrderStatusType.shipped.value
        order.save(update_fields=["status"])

        return JsonResponse({"success": True})