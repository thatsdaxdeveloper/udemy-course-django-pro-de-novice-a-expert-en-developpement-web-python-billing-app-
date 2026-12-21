from django.urls import path

from apps.billing.views import register_customer, add_invoice, index, toggle_invoice_paid, delete_invoice, \
    detail_invoice, invoice_pdf

app_name = "billing"

urlpatterns = [
    path("", index, name="index"),
    path("register_customer/", register_customer, name="register_customer"),
    path("add_invoice/", add_invoice, name="add_invoice"),
    path("invoice/<int:invoice_id>/", detail_invoice, name="detail_invoice"),
    path("invoice/<int:invoice_id>/toggle-paid/", toggle_invoice_paid, name="toggle_invoice_paid"),
    path("invoice/<int:invoice_id>/delete/", delete_invoice, name="delete_invoice", ),
    path("invoice/<int:invoice_id>/pdf/",invoice_pdf,name="invoice_pdf",),
]
