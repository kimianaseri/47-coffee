from django.urls import path,include
from .. import views

urlpatterns = [
    path("order/list/",views.AdminOrderListView.as_view(),name="order-list"),
    path("order/<int:pk>/detail/",views.AdminOrderDetailView.as_view(),name="order-detail"),
    path("order/<int:pk>/invoice/",views.AdminOrderInvoiceView.as_view(),name="order-invoice"),
    path(
        "orders/<int:pk>/invoice/download/",
        views.AdminOrderInvoicePDFView.as_view(),
        name="order-invoice-download",
    ),
    path(
        "order/<int:pk>/ship/",
        views.OrderShipView.as_view(),  
        name="order-ship"
    ),

]