from django.conf import settings
from django.utils import timezone
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from api.emails import format_quote_text, quote_whatsapp_url, send_quote_reply_to_client, send_quote_to_studio
from api.models import GalleryImage, QuoteRequest
from api.permissions import IsAdminOrReadOnly, IsStaff
from api.serializers import (
    GalleryImageSerializer,
    QuoteCreateSerializer,
    QuoteReplySerializer,
    QuoteSerializer,
)


class ContactView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response(
            {
                "email": settings.CONTACT_EMAIL,
                "whatsapp": settings.WHATSAPP_E164,
                "whatsapp_url": f"https://wa.me/{settings.WHATSAPP_E164}",
                "instagram": settings.INSTAGRAM_URL,
            }
        )


class GalleryListCreateView(APIView):
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    permission_classes = [IsAdminOrReadOnly]

    def get(self, request):
        kind = request.query_params.get("kind", "")
        qs = GalleryImage.objects.all()
        if kind in {GalleryImage.KIND_PORTFOLIO, GalleryImage.KIND_FLASH}:
            qs = qs.filter(kind=kind)
        serializer = GalleryImageSerializer(qs, many=True, context={"request": request})
        return Response(serializer.data)

    def post(self, request):
        serializer = GalleryImageSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class GalleryDetailView(APIView):
    permission_classes = [IsStaff]

    def delete(self, request, pk):
        try:
            item = GalleryImage.objects.get(pk=pk)
        except GalleryImage.DoesNotExist:
            return Response({"detail": "Imagem não encontrada."}, status=status.HTTP_404_NOT_FOUND)
        if item.image:
            item.image.delete(save=False)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class QuoteCreateView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request):
        serializer = QuoteCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        quote = serializer.save()
        send_quote_to_studio(quote)
        text = format_quote_text(quote)
        return Response(
            {
                "id": quote.id,
                "whatsapp_url": quote_whatsapp_url(text),
            },
            status=status.HTTP_201_CREATED,
        )


class QuoteListView(APIView):
    permission_classes = [IsStaff]

    def get(self, request):
        qs = QuoteRequest.objects.all()
        serializer = QuoteSerializer(qs, many=True, context={"request": request})
        return Response(serializer.data)


class QuoteReplyView(APIView):
    permission_classes = [IsStaff]

    def post(self, request, pk):
        try:
            quote = QuoteRequest.objects.get(pk=pk)
        except QuoteRequest.DoesNotExist:
            return Response({"detail": "Orçamento não encontrado."}, status=status.HTTP_404_NOT_FOUND)
        serializer = QuoteReplySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        quote.reply_text = serializer.validated_data["reply_text"].strip()
        quote.status = QuoteRequest.STATUS_ANSWERED
        quote.replied_at = timezone.now()
        quote.save(update_fields=["reply_text", "status", "replied_at"])
        send_quote_reply_to_client(quote)
        return Response(QuoteSerializer(quote, context={"request": request}).data)
