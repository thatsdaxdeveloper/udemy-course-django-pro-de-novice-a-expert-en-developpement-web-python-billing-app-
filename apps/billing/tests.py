from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.billing.models import Article, Customer, Invoice


class IndexTests(TestCase):
    def test_index_renders_base_and_welcome(self):
        response = self.client.get(reverse('billing:index'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'billing/index.html')
        self.assertTemplateUsed(response, 'base.html')
        self.assertContains(response, 'Bienvenue dans votre espace de facturation')

    def test_search_filters_invoices_and_preserves_query_in_pagination(self):
        user = get_user_model().objects.create_user(username="test")
        matching = Customer.objects.create(name="Alice & Co", created_by=user)
        other = Customer.objects.create(name="Bob", created_by=user)
        for _ in range(3):
            Invoice.objects.create(customer=matching, created_by=user)
        Invoice.objects.create(customer=other, created_by=user)

        response = self.client.get(reverse("billing:index"), {"q": "  ALICE &  "})

        self.assertEqual(response.context["page_obj"].paginator.count, 3)
        self.assertContains(response, 'value="ALICE &amp;"')
        self.assertContains(response, '?q=ALICE%20%26&amp;page=2', html=False)
        response = self.client.get(reverse("billing:index"), {"q": "ALICE &", "page": 2})
        self.assertEqual(len(response.context["page_obj"]), 1)
        self.assertEqual(response.context["page_obj"][0].customer, matching)

    def test_search_with_no_results(self):
        response = self.client.get(reverse("billing:index"), {"q": "absent"})
        self.assertContains(response, "No invoices found")


class DetailInvoiceTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="test")
        customer = Customer.objects.create(name="Client exemple", created_by=user)
        self.invoice = Invoice.objects.create(customer=customer, created_by=user, comment="Commentaire")
        self.other_invoice = Invoice.objects.create(customer=customer, created_by=user)

    def test_displays_only_invoice_articles_and_total(self):
        Article.objects.create(invoice=self.invoice, name="Article A", description="Description A", quantity=2, price=Decimal("12.50"))
        Article.objects.create(invoice=self.invoice, name="Article B", quantity=1, price=Decimal("3.00"))
        Article.objects.create(invoice=self.other_invoice, name="Article ailleurs", quantity=1, price=Decimal("99.00"))

        response = self.client.get(reverse("billing:detail_invoice", args=[self.invoice.pk]))

        self.assertContains(response, "Client exemple")
        self.assertContains(response, "Commentaire")
        self.assertContains(response, "Article A")
        self.assertContains(response, "Description A")
        self.assertContains(response, "Article B")
        self.assertContains(response, "Total de la facture : 28.00")
        self.assertNotContains(response, "Article ailleurs")
        self.assertContains(self.client.get(reverse("billing:index")), reverse("billing:detail_invoice", args=[self.invoice.pk]))

    def test_invoice_without_articles(self):
        response = self.client.get(reverse("billing:detail_invoice", args=[self.invoice.pk]))
        self.assertContains(response, "Aucun article pour cette facture.")

    def test_missing_invoice_returns_404(self):
        response = self.client.get(reverse("billing:detail_invoice", args=[99999]))
        self.assertEqual(response.status_code, 404)


class AddInvoiceTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="test", password="password")
        self.customer = Customer.objects.create(name="Client", created_by=self.user)
        self.client.force_login(self.user)
        self.url = reverse("billing:add_invoice")
        self.data = {
            "customer": str(self.customer.pk),
            "invoice_type": "invoice",
            "comment": "Test",
            "invoice_articles-TOTAL_FORMS": "2",
            "invoice_articles-INITIAL_FORMS": "0",
            "invoice_articles-MIN_NUM_FORMS": "1",
            "invoice_articles-MAX_NUM_FORMS": "1000",
            "invoice_articles-0-name": "Article A",
            "invoice_articles-0-quantity": "2",
            "invoice_articles-0-price": "12.50",
            "invoice_articles-1-name": "Article B",
            "invoice_articles-1-quantity": "1",
            "invoice_articles-1-price": "3.00",
        }

    def test_form_is_displayed(self):
        response = self.client.get(self.url)
        self.assertContains(response, "Enregistrer une nouvelle facture")
        self.assertContains(response, "invoice_articles-TOTAL_FORMS")

    def test_creates_invoice_and_articles(self):
        response = self.client.post(self.url, self.data)
        self.assertRedirects(response, reverse("billing:index"))
        invoice = Invoice.objects.get()
        self.assertEqual(invoice.created_by, self.user)
        self.assertEqual(invoice.customer, self.customer)
        self.assertEqual(invoice.total_amount, Decimal("28.00"))
        self.assertEqual(invoice.invoice_articles.get(name="Article A").total, Decimal("25.00"))

    def test_invalid_article_does_not_save_invoice(self):
        self.data["invoice_articles-0-price"] = "-1"
        response = self.client.post(self.url, self.data)
        self.assertContains(response, "Le prix ne peut pas être négatif.")
        self.assertFalse(Invoice.objects.exists())
        self.assertFalse(Article.objects.exists())

    def test_requires_an_article(self):
        self.data["invoice_articles-TOTAL_FORMS"] = "0"
        response = self.client.post(self.url, self.data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Invoice.objects.exists())

    def test_anonymous_post_is_not_saved(self):
        self.client.logout()
        response = self.client.post(self.url, self.data)
        self.assertContains(response, "Vous devez être connecté")
        self.assertFalse(Invoice.objects.exists())

    def test_empty_post_is_invalid(self):
        response = self.client.post(self.url, {})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Invoice.objects.exists())
