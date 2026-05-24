from rest_framework import serializers
from .models import Document


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = [
            "id",
            "title",
            "file",
            "file_type",
            "extracted_text",
            "summary",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "extracted_text",
            "summary",
            "created_at",
            "updated_at",
        ]
        