from django.urls import path

from apps.billing.views import register_customer, add_invoice, index

app_name = "billing"

urlpatterns = [
    path("", index, name="index"),
    path("register_customer/", register_customer, name="register_customer"),
    path("add_invoice/", add_invoice, name="add_invoice"),
]
