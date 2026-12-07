from django.core.management.base import BaseCommand

from support.search import search_documents


ANSWERABLE_CASES = (
    ("password reset", False, "reset-password"),
    ("download invoice", False, "download-invoice"),
    ("verify support ticket", True, "staff-password-reset"),
    ("regain access to my account", False, "reset-password"),
)


class Command(BaseCommand):
    help = "Evaluate keyword retrieval against the seeded sample documents."

    def handle(self, *args, **options):
        hits = 0

        for query, include_staff, expected_slug in ANSWERABLE_CASES:
            results = search_documents(query, include_staff=include_staff)
            slugs = list(results.values_list("slug", flat=True))
            hit = expected_slug in slugs
            hits += int(hit)
            self.stdout.write(f"{'HIT' if hit else 'MISS'} | {query} | {slugs}")

        total = len(ANSWERABLE_CASES)
        self.stdout.write(f"\nHit@5: {hits}/{total} ({hits / total:.0%})")

        staff_query = "verify support ticket"
        customer_results = list(
            search_documents(staff_query).values_list("slug", flat=True)
        )
        staff_visible = "staff-password-reset" in customer_results
        self.stdout.write(
            f"Staff-only document visible to customer: {staff_visible}"
        )

        unsupported_results = list(
            search_documents("shipping insurance").values_list("slug", flat=True)
        )
        self.stdout.write(f"Unsupported query results: {unsupported_results}")