from django.shortcuts import render

from apps.billing.models import Invoice


# Create your views here.
def index(request):
    invoices = Invoice.objects.select_related("customer", "created_by").all()
    context = {
        "invoices": invoices,
    }
    return render(request, "billing/index.html", context)
