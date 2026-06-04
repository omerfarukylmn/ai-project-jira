from django.urls import path

from .views import (
    NoteListCreateAPIView,
    NoteDetailAPIView,
    NoteDocumentUploadAPIView,
    NoteAISummaryAPIView,
    NoteAITagsAPIView,
    NoteLinkAPIView,
    home,
    note_create,
    note_detail,
    note_delete,
    ai_generate_summary,
    ai_generate_tags,
)

urlpatterns = [
    path("api/notes/", NoteListCreateAPIView.as_view(), name="note-list-create"),
    path("api/notes/upload-document/", NoteDocumentUploadAPIView.as_view(), name="note-document-upload"),
    path("api/notes/<int:note_id>/", NoteDetailAPIView.as_view(), name="note-detail-api"),

    path(
        "api/notes/<int:note_id>/ai-summary/",
        NoteAISummaryAPIView.as_view(),
        name="note-ai-summary-api",
    ),
    path(
        "api/notes/<int:note_id>/ai-tags/",
        NoteAITagsAPIView.as_view(),
        name="note-ai-tags-api",
    ),
    path(
        "api/notes/<int:note_id>/links/",
        NoteLinkAPIView.as_view(),
        name="note-links-api",
    ),

    path("", home, name="home"),
    path("notes/create/", note_create, name="note-create"),
    path("notes/<int:note_id>/", note_detail, name="note-detail"),
    path("notes/<int:note_id>/delete/", note_delete, name="note-delete"),
    path("notes/<int:note_id>/ai-summary/", ai_generate_summary, name="ai-summary"),
    path("notes/<int:note_id>/ai-tags/", ai_generate_tags, name="ai-tags"),
    
]