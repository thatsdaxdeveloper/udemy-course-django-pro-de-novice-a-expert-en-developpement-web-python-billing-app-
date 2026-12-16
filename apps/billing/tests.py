from django.test import SimpleTestCase
from django.urls import reverse


class IndexTests(SimpleTestCase):
    def test_index_renders_base_and_welcome(self):
        response = self.client.get(reverse('billing:index'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'billing/index.html')
        self.assertTemplateUsed(response, 'base.html')
        self.assertContains(response, 'Bienvenue dans votre espace de facturation')
