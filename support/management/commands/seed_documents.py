from django.core.management.base import BaseCommand

from support.models import Document


class Command(BaseCommand):
    help = "Load sample support documents."

    def handle(self, *args, **options):
        documents = [
            (
                "reset-password",
                "Reset your password",
                "On the sign-in page, choose Forgot password to request a reset link.",
                Document.Audience.CUSTOMER,
            ),
            (
                "download-invoice",
                "Download an invoice",
                "Open Billing, select an invoice, and choose Download PDF.",
                Document.Audience.CUSTOMER,
            ),
            (
                "staff-password-reset",
                "Staff password reset procedure",
                "Verify the support ticket before starting a password reset.",
                Document.Audience.STAFF,
            ),
        ]

        for slug, title, body, audience in documents:
            Document.objects.update_or_create(
                slug=slug,
                defaults={"title": title, "body": body, "audience": audience},
            )

        self.stdout.write(self.style.SUCCESS(f"Loaded {len(documents)} documents."))
