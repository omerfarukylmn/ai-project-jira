from django.urls import path
from .views import (
    NoteListCreateAPIView,
    NoteDetailAPIView,
    home,
    note_create,
    note_detail,
    ai_generate_summary,
    ai_generate_tags,
)
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path('api/notes/', NoteListCreateAPIView.as_view(), name='note-list-create'),
    path('api/notes/<int:note_id>/', NoteDetailAPIView.as_view(), name='note-detail-api'),
    path('', home, name='home'),
    path('notes/create/', note_create, name='note-create'),
    path('notes/<int:note_id>/', note_detail, name='note-detail'),
    path('notes/<int:note_id>/ai-summary/', ai_generate_summary, name='ai-summary'),
    path('notes/<int:note_id>/ai-tags/', ai_generate_tags, name='ai-tags'),
    path("admin/", admin.site.urls),
    path("api/documents/", include("documents.urls")),
    path("api-auth/", include("rest_framework.urls")),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)