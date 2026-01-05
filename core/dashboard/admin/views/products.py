from typing import Any
from django.db.models.base import Model as Model
from django.db.models.query import QuerySet
from django.forms.forms import BaseForm
from django.http.response import HttpResponse
from django.views.generic import (
    View,
    TemplateView,
    UpdateView,
    ListView,
    DeleteView,
    CreateView
)
from django.contrib.auth.mixins import LoginRequiredMixin
from dashboard.permissions import HasAdminAccessPermission
from django.contrib.auth import views as auth_views
from dashboard.admin.forms import *
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from accounts.models import Profile
from django.shortcuts import redirect
from django.contrib import messages
from shop.models import ProductModel, ProductCategoryModel, ProductStatusType,ProductGrindTypeModel, ProductCoffeeWeightModel,ProductCategoryModel
from django.core.exceptions import FieldError

class AdminProductListView(LoginRequiredMixin, HasAdminAccessPermission, ListView):
    template_name = "dashboard/admin/products/product-list.html"

    def get_queryset(self):
        queryset = ProductModel.objects.all()
        if search_q := self.request.GET.get("q"):
            queryset = queryset.filter(title__icontains=search_q)
        if category_id := self.request.GET.get("category_id"):
            queryset = queryset.filter(category__id=category_id)
        if min_price := self.request.GET.get("min_price"):
            queryset = queryset.filter(price__gte=min_price)
        if max_price := self.request.GET.get("max_price"):
            queryset = queryset.filter(price__lte=max_price)
        if order_by := self.request.GET.get("order_by"):
            try:
                queryset = queryset.order_by(order_by)
            except FieldError:
                pass
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        queryset = self.get_queryset()
        context["total_items"] = self.get_queryset().count()
        context["active_products"] = queryset.filter(status=ProductStatusType.PUBLISH.value).count() 
        context["deactive_products"] = queryset.filter(status=ProductStatusType.DRAFT.value).count() 
        context["categories"] = ProductCategoryModel.objects.all()
        context["total_categories"] = ProductCategoryModel.objects.count()
        return context

class AdminProductCreateView(LoginRequiredMixin, HasAdminAccessPermission, SuccessMessageMixin, CreateView):
    template_name = "dashboard/admin/products/product-create.html"
    queryset = ProductModel.objects.all()
    form_class = ProductForm
    success_message = "ایجاد محصول با موفقیت انجام شد"

    def form_valid(self, form):
        form.instance.user = self.request.user
        super().form_valid(form)
        return redirect(reverse_lazy("dashboard:admin:product-edit", kwargs={"pk": form.instance.pk}))

    def get_success_url(self):
        return reverse_lazy("dashboard:admin:product-list")

class AdminProductEditView(LoginRequiredMixin, HasAdminAccessPermission, SuccessMessageMixin, UpdateView):
    template_name = "dashboard/admin/products/product-edit.html"
    queryset = ProductModel.objects.all()
    form_class = ProductForm
    success_message = "ویرایش محصول با موفقیت انجام شد"

    def get_success_url(self):
        return reverse_lazy("dashboard:admin:product-edit", kwargs={"pk": self.get_object().pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["image_form"] = ProductMainImageForm()
        parent_categories = ProductCategoryModel.objects.filter(parent__isnull=True)
        categories_to_show = []

        for parent in parent_categories:
            children = parent.children.all()
            if children.exists():
                # اگر فرزند داشت، فقط فرزندها اضافه می‌کنیم
                categories_to_show.extend(children)
            else:
                # اگر فرزند نداشت، خود مادر اضافه می‌شود
                categories_to_show.append(parent)
        
        context['categories'] = categories_to_show
        if self.request.POST:
            context["variant_formset"] = VariantFormSet(
                self.request.POST,
                instance=self.object
            )
        else:
            context["variant_formset"] = VariantFormSet(instance=self.object)
        context["product"] = self.get_object()
        return context

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        obj.product_images.prefetch_related()
        return obj



class AdminProductDeleteView(LoginRequiredMixin, HasAdminAccessPermission, SuccessMessageMixin, DeleteView):
    template_name = "dashboard/admin/products/product-delete.html"
    queryset = ProductModel.objects.all()
    success_url = reverse_lazy("dashboard:admin:product-list")
    success_message = "حذف محصول با موفقیت انجام شد"

class AdminProductChangeImageView(LoginRequiredMixin, HasAdminAccessPermission, UpdateView):
    model = ProductModel
    form_class = ProductMainImageForm
    http_method_names = ['post']

    def get_success_url(self):
        return reverse_lazy('dashboard:admin:product-edit', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'تصویر محصول با موفقیت به‌روز شد.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, 'خطا در آپلود تصویر. لطفاً دوباره تلاش کنید.')
        return redirect(self.get_success_url())


class AdminProductRemoveMainImageView(LoginRequiredMixin, HasAdminAccessPermission, View):
    def post(self, request, pk):
        product = get_object_or_404(ProductModel, pk=pk)
        product.image.delete(save=False)  # حذف فایل از storage
        product.image = None  # یا می‌تونی default image بذاری
        product.save()
        messages.success(request, "تصویر اصلی محصول حذف شد")
        return redirect('dashboard:admin:product-edit', pk=pk)
