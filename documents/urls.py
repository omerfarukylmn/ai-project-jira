from django.urls import path

from .views import (
    DocumentUploadAPIView,
    UserDocumentListAPIView,
    DocumentDetailAPIView,
)

urlpatterns = [
    path("upload/", DocumentUploadAPIView.as_view(), name="document-upload"),
    path("", UserDocumentListAPIView.as_view(), name="document-list"),
    path("<int:document_id>/", DocumentDetailAPIView.as_view(), name="document-detail"),
]