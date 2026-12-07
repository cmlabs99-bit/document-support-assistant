from django.core.management.base import BaseCommand

from support.search import hybrid_search_documents, search_documents

ANSWERABLE_CASES = (
    ("password reset", False, "reset-password"),
    ("download invoice", False, "download-invoice"),
    ("verify support ticket", True, "staff-password-reset"),
    ("regain access to my account", False, "reset-password"),
)


class Command(BaseCommand):
    help = "Evaluate keyword or hybrid retrieval against the sample documents."

    def add_arguments(self, parser):
        parser.add_argument("--mode", choices=("keyword", "hybrid"), default="keyword")

    def handle(self, *args, **options):
        mode = options["mode"]
        search = search_documents if mode == "keyword" else hybrid_search_documents
        first_place_hits = 0
        top_five_hits = 0

        for query, include_staff, expected_slug in ANSWERABLE_CASES:
            results = search(query, include_staff=include_staff)
            slugs = [document.slug for document in results]

            first_place_hits += int(slugs[:1] == [expected_slug])
            top_five_hits += int(expected_slug in slugs)
            self.stdout.write(f"{query} | expected={expected_slug} | results={slugs}")

        total = len(ANSWERABLE_CASES)
        self.stdout.write(f"\n{mode} Hit@1: {first_place_hits}/{total}")
        self.stdout.write(f"{mode} Hit@5: {top_five_hits}/{total}")

        customer_results = search("verify support ticket", include_staff=False)
        staff_visible = any(doc.slug == "staff-password-reset" for doc in customer_results)
        self.stdout.write(f"Staff-only document visible to customer: {staff_visible}")

        unsupported_results = search("shipping insurance", include_staff=False)
        self.stdout.write(
            f"Unsupported-query candidates: {[doc.slug for doc in unsupported_results]}"
        )