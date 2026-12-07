from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from support.search import hybrid_search_documents, search_documents
from openai import OpenAIError

from support.answers import select_answer

from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})


class QuestionSerializer(serializers.Serializer):
    question = serializers.CharField(max_length=500)
    generate_answer = serializers.BooleanField(default=False)
    search_mode = serializers.ChoiceField(
        choices=("keyword", "hybrid"),
        default="keyword",
    )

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
    include_staff = request.user.is_staff
    search_mode = serializer.validated_data["search_mode"]

    try:
        if search_mode == "hybrid":
            documents = hybrid_search_documents(question, include_staff=include_staff)
        else:
            documents = search_documents(question, include_staff=include_staff)
    except OpenAIError:
        return Response({"status": "search_unavailable", "sources": []}, status=503)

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

@require_GET
@never_cache
def session_status(request):
    if request.user.is_authenticated:
        return JsonResponse({
            "authenticated": True,
            "csrfToken": get_token(request),
        })

    return JsonResponse({"authenticated": False})