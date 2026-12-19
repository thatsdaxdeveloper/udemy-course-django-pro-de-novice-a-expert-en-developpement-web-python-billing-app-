from django.contrib import admin

from apps.billing.models import Invoice, Article, Customer


# Register your models here.
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "sex", "city", "age_range", "created_by", "created_at")


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("name", "quantity", "price", "total_price")


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("customer", "invoice_type", "total_amount", "paid", "created_by", "created_at")
