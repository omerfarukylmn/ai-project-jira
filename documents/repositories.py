from typing import Optional
from django.contrib.auth import get_user_model
from .models import Document

User = get_user_model()


class DocumentRepository:
    """
    Document veri erişim işlemleri bu sınıf üzerinden yapılır.
    View veya service katmanında doğrudan ORM çağrısı yapılmaması hedeflenir.
    """

    @staticmethod
    def create_document(
        owner: User,
        title: str,
        file,
        file_type: str,
        extracted_text: Optional[str] = None
    ) -> Document:
        return Document.objects.create(
            owner=owner,
            title=title,
            file=file,
            file_type=file_type,
            extracted_text=extracted_text
        )

    @staticmethod
    def get_user_documents(owner: User):
        return Document.objects.filter(owner=owner)

    @staticmethod
    def get_document_by_id(document_id: int, owner: User) -> Optional[Document]:
        return Document.objects.filter(id=document_id, owner=owner).first()

    @staticmethod
    def update_summary(document: Document, summary: str) -> Document:
        document.summary = summary
        document.save(update_fields=["summary", "updated_at"])
        return document

    @staticmethod
    def search_user_documents(owner: User, query: str):
        return Document.objects.filter(
            owner=owner,
            extracted_text__icontains=query
        )