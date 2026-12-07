from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from support.search import search_documents


@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})


class QuestionSerializer(serializers.Serializer):
    question = serializers.CharField(max_length=500)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def ask_question(request):
    serializer = QuestionSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    documents = search_documents(
        serializer.validated_data["question"],
        include_staff=request.user.is_staff,
    )
    sources = [
        {"slug": document.slug, "title": document.title, "excerpt": document.body[:280]}
        for document in documents
    ]

    return Response({
        "status": "sources_found" if sources else "no_sources",
        "sources": sources,
    })