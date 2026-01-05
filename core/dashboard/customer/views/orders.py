from django.views.generic import UpdateView,DeleteView,CreateView,ListView,DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from dashboard.permissions import HasCustomerAccessPermission
from django.shortcuts import get_object_or_404
from dashboard.customer.forms import *
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import FieldError
from order.models import OrderModel,OrderStatusType
from django.template.loader import render_to_string
from weasyprint import HTML
from django.views import View
from cart.cart import CartSession
from django.http import JsonResponse,HttpResponse
from django.db.models import Q




class CustomerOrderListView(LoginRequiredMixin, HasCustomerAccessPermission, ListView):
    template_name = "dashboard/customer/orders/order-list.html"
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
                Q(order_items__variant__product__title__icontains=search_q)  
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
        context["total_items"] = self.get_queryset().count()
        context["status_types"] = OrderStatusType.choices  
        return context

class CustomerOrderDetailView(LoginRequiredMixin, HasCustomerAccessPermission, DetailView):
    template_name = "dashboard/customer/orders/order-detail.html"

    def get_queryset(self):
        return OrderModel.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cart = CartSession(self.request.session)

        context['cart_items'] = cart.get_cart_items()
        context['total_quantity'] = cart.get_total_quantity()

        return context



class CustomerOrderInvoiceView(LoginRequiredMixin, HasCustomerAccessPermission, DetailView):
    template_name = "dashboard/customer/orders/order-invoice.html"

    def get_queryset(self):
        return OrderModel.objects.filter(user=self.request.user,status=OrderStatusType.success.value)



class CustomerOrderInvoicePDFView(LoginRequiredMixin, HasCustomerAccessPermission, View):
    def get(self, request, pk, *args, **kwargs):
        order = get_object_or_404(OrderModel, pk=pk, user=request.user, status=OrderStatusType.success.value)

        html_string = render_to_string('dashboard/customer/orders/order-invoice.html', {'object': order})
        pdf_file = HTML(string=html_string).write_pdf()

        response = HttpResponse(pdf_file, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="Invoice-{order.id}.pdf"'
        return response

