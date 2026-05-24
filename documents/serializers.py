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
        
class DocumentUploadSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    file = serializers.FileField()

    def validate_file(self, value):
        allowed_extensions = [".pdf", ".txt"]
        file_name = value.name.lower()

        if not any(file_name.endswith(ext) for ext in allowed_extensions):
            raise serializers.ValidationError(
                "Sadece PDF ve TXT dosyaları yüklenebilir."
            )

        return value        