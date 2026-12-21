from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import render, redirect

from apps.billing.forms import ArticleFormSet, CustomerForm, InvoiceForm
from apps.billing.models import Invoice


# Create your views here.
def index(request):
    query = request.GET.get("query", "").strip()
    invoices = Invoice.objects.select_related("customer", "created_by").all()

    if query:
        invoices = invoices.filter(
            Q(customer__name__icontains=query)
        )

    paginator = Paginator(invoices, 2)

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "query": query
    }
    return render(request, "billing/index.html", context)


def register_customer(request):
    if request.method == "POST":
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save(commit=False)
            customer.created_by = request.user
            customer.save()
            messages.success(request, "Customer registered successfully")
            return redirect("billing:register_customer")
    else:
        form = CustomerForm()

    return render(request, "billing/register_customer.html", {"form": form})


def add_invoice(request):
    form = InvoiceForm(request.POST if request.method == "POST" else None)
    articles = ArticleFormSet(request.POST if request.method == "POST" else None)

    if request.method == "POST":
        form_valid = form.is_valid()
        articles_valid = articles.is_valid()
        if not request.user.is_authenticated:
            form.add_error(None, "Vous devez être connecté pour enregistrer une facture.")
        elif form_valid and articles_valid:
            with transaction.atomic():
                invoice = form.save(commit=False)
                invoice.created_by = request.user
                invoice.save()
                articles.instance = invoice
                for article in articles.save(commit=False):
                    article.total = article.total_price
                    article.save()
            messages.success(request, "Facture enregistrée avec succès.")
            return redirect("billing:index")

    return render(request, "billing/add_invoice.html", {"form": form, "articles": articles})

    