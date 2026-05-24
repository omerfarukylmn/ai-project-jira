from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .repositories import DocumentRepository
from .serializers import DocumentSerializer, DocumentUploadSerializer
from .services import DocumentTextExtractor
from rest_framework.generics import GenericAPIView


class DocumentUploadAPIView(GenericAPIView):
    """
    Kullanıcının PDF/TXT doküman yüklemesini sağlar.
    Veritabanı işlemleri doğrudan ORM ile değil, DocumentRepository üzerinden yapılır.
    """

    serializer_class = DocumentUploadSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        uploaded_file = serializer.validated_data["file"]
        title = serializer.validated_data["title"]

        try:
            file_type = DocumentTextExtractor.get_file_type(uploaded_file.name)
            extracted_text = DocumentTextExtractor.extract_text(
                uploaded_file,
                file_type
            )

            document = DocumentRepository.create_document(
                owner=request.user,
                title=title,
                file=uploaded_file,
                file_type=file_type,
                extracted_text=extracted_text
            )

            response_serializer = DocumentSerializer(document)

            return Response(
                {
                    "message": "Doküman başarıyla yüklendi.",
                    "document": response_serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )

        except Exception as error:
            return Response(
                {"error": f"Doküman yüklenirken hata oluştu: {str(error)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    """
    Kullanıcının PDF/TXT doküman yüklemesini sağlar.
    Veritabanı işlemleri doğrudan ORM ile değil, DocumentRepository üzerinden yapılır.
    """

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = DocumentUploadSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        uploaded_file = serializer.validated_data["file"]
        title = serializer.validated_data["title"]

        try:
            file_type = DocumentTextExtractor.get_file_type(uploaded_file.name)
            extracted_text = DocumentTextExtractor.extract_text(
                uploaded_file,
                file_type
            )

            document = DocumentRepository.create_document(
                owner=request.user,
                title=title,
                file=uploaded_file,
                file_type=file_type,
                extracted_text=extracted_text
            )

            response_serializer = DocumentSerializer(document)

            return Response(
                {
                    "message": "Doküman başarıyla yüklendi.",
                    "document": response_serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )

        except Exception as error:
            return Response(
                {"error": f"Doküman yüklenirken hata oluştu: {str(error)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class UserDocumentListAPIView(APIView):
    """
    Kullanıcının kendi dokümanlarını listeler.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        documents = DocumentRepository.get_user_documents(owner=request.user)
        serializer = DocumentSerializer(documents, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)


class DocumentDetailAPIView(APIView):
    """
    Kullanıcının kendisine ait tek bir dokümanı görüntülemesini sağlar.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, document_id):
        document = DocumentRepository.get_document_by_id(
            document_id=document_id,
            owner=request.user
        )

        if document is None:
            return Response(
                {"error": "Doküman bulunamadı."},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = DocumentSerializer(document)
        return Response(serializer.data, status=status.HTTP_200_OK)