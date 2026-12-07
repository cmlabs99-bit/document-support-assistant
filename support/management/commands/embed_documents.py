from django.core.management.base import BaseCommand, CommandError

from support.embeddings import embed_texts
from support.models import Document


class Command(BaseCommand):
    help = "Generate embeddings for the sample support documents."

    def handle(self, *args, **options):
        documents = list(Document.objects.order_by("slug"))
        if not documents:
            raise CommandError("Run seed_documents first.")

        texts = [f"{document.title}\n{document.body}" for document in documents]
        vectors = embed_texts(texts)

        for document, vector in zip(documents, vectors, strict=True):
            document.embedding = vector

        Document.objects.bulk_update(documents, ["embedding"])
        self.stdout.write(self.style.SUCCESS(f"Embedded {len(documents)} documents."))