from django import forms

from apps.billing.models import Article, Customer, Invoice


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            "name",
            "email",
            "phone",
            "address",
            "sex",
            "city",
            "age_range"
        ]

    def clean_name(self):
        name = self.cleaned_data['name']

        if len(name) < 3:
            raise forms.ValidationError(
                "Le nom doit contenir au moins 3 caractères."
            )

        return name


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ["customer", "invoice_type", "paid", "comment"]
        labels = {
            "customer": "Client",
            "invoice_type": "Type de facture",
            "paid": "Payée",
            "comment": "Commentaire",
        }


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["name", "description", "quantity", "price"]
        labels = {
            "name": "Nom",
            "description": "Description",
            "quantity": "Quantité",
            "price": "Prix unitaire",
        }

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price < 0:
            raise forms.ValidationError("Le prix ne peut pas être négatif.")
        return price


ArticleFormSet = forms.inlineformset_factory(
    Invoice, Article, form=ArticleForm, extra=0, min_num=1,
    validate_min=True, can_delete=False,
)
