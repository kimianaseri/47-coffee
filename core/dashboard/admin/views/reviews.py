from django.views.generic import UpdateView,DeleteView,CreateView,ListView,DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from dashboard.permissions import HasAdminAccessPermission

from dashboard.admin.forms import *
from django.contrib.messages.views import SuccessMessageMixin 
from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import FieldError
from review.models import ReviewModel,ReviewStatusType

from django.core.exceptions import FieldError

class AdminReviewListView(LoginRequiredMixin, HasAdminAccessPermission, ListView):
    model = ReviewModel
    template_name = "dashboard/admin/reviews/review-list.html"
    paginate_by = 10

    def get_paginate_by(self, queryset):
        return self.request.GET.get('page_size',self.paginate_by)

    def post(self, request, *args, **kwargs):
        form = ReviewActionForm(request.POST)

        if not form.is_valid():
            messages.error(request, "درخواست نامعتبر است")
            return redirect(self.request.path)

        form.execute()

        messages_map = {
            "approve": ("success", "نظر تایید شد"),
            "reject": ("warning", "نظر رد شد"),
            "delete": ("error", "نظر حذف شد"),
        }

        level, text = messages_map.get(
            form.cleaned_data["action"],
            ("info", "عملیات انجام شد")
        )

        getattr(messages, level)(request, text)
        return redirect(self.request.path)

    def get_queryset(self):
        queryset = super().get_queryset()

        search_q = self.request.GET.get("q")
        status = self.request.GET.get("status")
        order_by = self.request.GET.get("order_by")

        if search_q:
            queryset = queryset.filter(product__title__icontains=search_q)

        if status:
            queryset = queryset.filter(status=status)

        if order_by:
            try:
                queryset = queryset.order_by(order_by)
            except FieldError:
                pass

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_items"] = self.get_queryset().count()
        context["pending_count"] = ReviewModel.objects.filter(status=1).count()
        context["accepted_count"] = ReviewModel.objects.filter(status=2).count()
        context["rejected_count"] = ReviewModel.objects.filter(status=3).count()
        context["status_types"] = ReviewStatusType.choices
        return context



