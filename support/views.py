from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from support.search import search_documents
from openai import OpenAIError

from support.answers import select_answer

@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})


class QuestionSerializer(serializers.Serializer):
    question = serializers.CharField(max_length=500)
    generate_answer = serializers.BooleanField(default=False)

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def ask_question(request):
    serializer = QuestionSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    documents = search_documents(
        serializer.validated_data["question"],
        include_staff=request.user.is_staff,
    )
    question = serializer.validated_data["question"]
    
    sources = [
        {"slug": document.slug, "title": document.title, "excerpt": document.body[:280]}
        for document in documents
    ]

    if not sources or not serializer.validated_data["generate_answer"]:
        return Response({
            "status": "sources_found" if sources else "no_sources",
            "sources": sources,
        })

    try:
        answer = select_answer(question, sources)
    except OpenAIError:
        return Response({
            "status": "answer_unavailable",
            "sources": sources,
        }, status=503)

    if answer is None:
        return Response({
            "status": "insufficient_evidence",
            "sources": sources,
        })

    return Response({"status": "answered", "sources": sources, **answer})