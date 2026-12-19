from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


# Create your models here.
class Customer(models.Model):
    class AgeRange(models.TextChoices):
        UNDER_18 = "under_18", "Moins de 18 ans"
        FROM_18_TO_25 = "18_25", "18 à 25 ans"
        FROM_26_TO_35 = "26_35", "26 à 35 ans"
        FROM_36_TO_50 = "36_50", "36 à 50 ans"
        OVER_50 = "over_50", "Plus de 50 ans"

    class SexType(models.TextChoices):
        MALE = "M", "Male"
        FEMALE = "F", "Female"

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="registered_customers",
    )
    name = models.CharField(max_length=120)
    sex = models.CharField(max_length=1, choices=SexType.choices, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100, blank=True)
    age_range = models.CharField(max_length=32, choices=AgeRange.choices, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Customer"
        verbose_name_plural = "Customers"

    def __str__(self):
        return self.name


class Invoice(models.Model):
    class InvoiceType(models.TextChoices):
        RECEIPT = "receipt", "Reçu"
        INVOICE = "invoice", "Facture"
        PROFORMA = "proforma", "Facture pro forma"

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="invoices",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_invoices",
    )
    paid = models.BooleanField(default=False)
    invoice_type = models.CharField(max_length=32, choices=InvoiceType.choices, default=InvoiceType.PROFORMA)
    comment = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Invoice"
        verbose_name_plural = "Invoices"

    def __str__(self):
        return f"{self.customer.name} - {self.get_invoice_type_display()}"

    @property
    def total_amount(self):
        return sum(
            (article.total_price
            for article in self.invoice_articles.all()), Decimal("0.00"),
        )


class Article(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="invoice_articles")
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        default=1,
    )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Article"
        verbose_name_plural = "Articles"

    @property
    def total_price(self):
        return self.quantity * self.price

    def __str__(self):
        return f"{self.name} - {self.quantity} x {self.price} = {self.total_price}"
