from support.models import Document
from support.search import search_documents
from django.test import SimpleTestCase, TestCase
from django.urls import reverse


class HealthTests(SimpleTestCase):
    def test_health_endpoint_returns_ok(self):
        response = self.client.get(
            reverse("health"),
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

class DocumentSearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        Document.objects.create(
            slug="reset-password",
            title="Reset your password",
            body="Request a reset link from the sign-in page.",
            audience=Document.Audience.CUSTOMER,
        )
        Document.objects.create(
            slug="staff-password-reset",
            title="Staff password reset procedure",
            body="Verify the support ticket before resetting the password.",
            audience=Document.Audience.STAFF,
        )

    def test_customer_search_excludes_staff_documents(self):
        results = search_documents("password reset")
        self.assertEqual(
            list(results.values_list("slug", flat=True)),
            ["reset-password"],
        )

    def test_staff_search_includes_both_audiences(self):
        results = search_documents("password reset", include_staff=True)
        self.assertCountEqual(
            results.values_list("slug", flat=True),
            ["reset-password", "staff-password-reset"],
        )
