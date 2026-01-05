from django.urls import path, include

app_name = "customer"

urlpatterns = [
    # Keep distinct paths to avoid conflicts
    path("", include("dashboard.customer.urls.generals")),      
    path("addresses/", include("dashboard.customer.urls.addresses")),  
    path("profiles/", include("dashboard.customer.urls.profiles")),  
    path("orders/",include("dashboard.customer.urls.orders")),
]
