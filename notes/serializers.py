from rest_framework import serializers

from .models import Note


class NoteSerializer(serializers.ModelSerializer):
    linked_notes = serializers.PrimaryKeyRelatedField(
        many=True,
        read_only=True
    )

    referenced_by = serializers.PrimaryKeyRelatedField(
        many=True,
        read_only=True
    )

    class Meta:
        model = Note
        fields = [
            "id",
            "owner",
            "title",
            "content",
            "summary",
            "tags",
            "linked_notes",
            "referenced_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "owner",
            "created_at",
            "updated_at",
        ]