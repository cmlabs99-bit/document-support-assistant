from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
from support.models import Document
from pgvector.django import CosineDistance
from support.embeddings import embed_texts

MAX_VECTOR_DISTANCE = 0.64

def visible_documents(include_staff):
    documents = Document.objects.all()
    if include_staff:
        return documents
    return documents.filter(audience=Document.Audience.CUSTOMER)

def search_documents(query, *, include_staff=False):
    if not query.strip():
        return Document.objects.none()

    documents = visible_documents(include_staff)

    vector = SearchVector("title", "body", config="english")
    terms = SearchQuery(query, config="english")

    return (
        documents.annotate(search_vector=vector, rank=SearchRank(vector, terms))
        .filter(search_vector=terms)
        .order_by("-rank", "slug")[:5]
    )

def hybrid_search_documents(query, *, include_staff=False):
    if not query.strip():
        return []

    keyword_results = search_documents(query, include_staff=include_staff)
    vector = embed_texts([query])[0]
    vector_results = (
        visible_documents(include_staff)
        .filter(embedding__isnull=False)
        .alias(distance=CosineDistance("embedding", vector))
        .filter(distance__lte=MAX_VECTOR_DISTANCE)
        .order_by("distance", "slug")[:5]
    )

    documents = {}
    scores = {}

    for ranked_results in (keyword_results, vector_results):
        for rank, document in enumerate(ranked_results, start=1):
            documents[document.slug] = document
            scores[document.slug] = scores.get(document.slug, 0.0) + 1 / (60 + rank)

    ranked_slugs = sorted(scores, key=lambda slug: (-scores[slug], slug))
    return [documents[slug] for slug in ranked_slugs[:5]]