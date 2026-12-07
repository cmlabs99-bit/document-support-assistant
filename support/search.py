from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector

from support.models import Document


def search_documents(query, *, include_staff=False):
    if not query.strip():
        return Document.objects.none()

    documents = Document.objects.all()
    if not include_staff:
        documents = documents.filter(audience=Document.Audience.CUSTOMER)

    vector = SearchVector("title", "body", config="english")
    terms = SearchQuery(query, config="english")

    return (
        documents.annotate(search_vector=vector, rank=SearchRank(vector, terms))
        .filter(search_vector=terms)
        .order_by("-rank", "slug")[:5]
    )
