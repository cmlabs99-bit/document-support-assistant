from django.http import response

from support.models import Document
from support.search import search_documents
from django.test import SimpleTestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from unittest.mock import patch
from openai import OpenAIError

class HealthTests(SimpleTestCase):
    def test_health_endpoint_returns_ok(self):
        response = self.client.get(
            reverse("health"),
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

class DocumentSearchTests(APITestCase):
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

    def test_anonymous_user_cannot_ask(self):
        response = self.client.post(
            reverse("ask-question"), {"question": "password reset"}, format="json"
        )
        self.assertIn(response.status_code, (401, 403))

    def test_customer_receives_only_customer_sources(self):
        customer = get_user_model().objects.create_user(username="customer")
        self.client.force_authenticate(user=customer)

        response = self.client.post(
            reverse("ask-question"), {"question": "password reset"}, format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [source["slug"] for source in response.json()["sources"]],
            ["reset-password"],
        )

    def test_staff_receives_both_sources(self):
        staff = get_user_model().objects.create_user(username="staff", is_staff=True)
        self.client.force_authenticate(user=staff)

        response = self.client.post(
            reverse("ask-question"), {"question": "password reset"}, format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertCountEqual(
            [source["slug"] for source in response.json()["sources"]],
            ["reset-password", "staff-password-reset"],
        )

    def test_unmatched_question_returns_no_sources(self):
        customer = get_user_model().objects.create_user(username="customer")
        self.client.force_authenticate(user=customer)

        response = self.client.post(
            reverse("ask-question"), {"question": "shipping insurance"}, format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "no_sources", "sources": []})
        
    @patch("support.views.select_answer")
    def test_generated_answer_uses_only_customer_sources(self, mock_select):
        customer = get_user_model().objects.create_user(username="customer")
        self.client.force_authenticate(user=customer)
        mock_select.return_value = {
            "answer": "Request a reset link from the sign-in page.",
            "source_slug": "reset-password",
        }

        response = self.client.post(
            reverse("ask-question"),
            {"question": "password reset", "generate_answer": True},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "answered")
        self.assertEqual(response.json()["source_slug"], "reset-password")
        mock_select.assert_called_once()
        _, sources = mock_select.call_args.args
        self.assertEqual([source["slug"] for source in sources], ["reset-password"])

    @patch("support.views.select_answer", return_value=None)
    def test_unverified_answer_reports_insufficient_evidence(self, mock_select):
        customer = get_user_model().objects.create_user(username="customer")
        self.client.force_authenticate(user=customer)

        response = self.client.post(
            reverse("ask-question"),
            {"question": "password reset", "generate_answer": True},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "insufficient_evidence")

    @patch("support.views.select_answer", side_effect=OpenAIError("model unavailable"))
    def test_model_error_preserves_search_sources(self, mock_select):
        customer = get_user_model().objects.create_user(username="customer")
        self.client.force_authenticate(user=customer)

        response = self.client.post(
            reverse("ask-question"),
            {"question": "password reset", "generate_answer": True},
            format="json",
        )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["status"], "answer_unavailable")
        self.assertEqual(
            [source["slug"] for source in response.json()["sources"]],
            ["reset-password"],
        )

    @patch("support.search.embed_texts")
    def test_hybrid_search_excludes_staff_source_for_customer(self, mock_embed):
        vector = [1.0] + [0.0] * 1535
        Document.objects.update(embedding=vector)
        mock_embed.return_value = [vector]

        customer = get_user_model().objects.create_user(username="hybrid-customer")
        self.client.force_authenticate(user=customer)

        response = self.client.post(
            reverse("ask-question"),
            {"question": "regain access to my account", "search_mode": "hybrid"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [source["slug"] for source in response.json()["sources"]],
            ["reset-password"],
        )
        mock_embed.assert_called_once_with(["regain access to my account"])