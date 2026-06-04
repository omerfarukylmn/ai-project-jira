from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.decorators import login_required

from .models import Note
from .forms import NoteForm
from .repositories import NoteRepository
from .serializers import NoteSerializer
from .ai_service import generate_summary, generate_tags
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated

from .document_service import DocumentTextExtractor
from django.contrib.auth.decorators import login_required
from rest_framework.permissions import IsAuthenticated
from django.views.decorators.http import require_POST

class NoteListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        query = request.GET.get("q")
        tag = request.GET.get("tag")
        sort = request.GET.get("sort", "newest")

        notes = NoteRepository.search(
            owner=request.user,
            query=query,
            tag=tag,
            sort=sort
        )

        serializer = NoteSerializer(notes, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = NoteSerializer(data=request.data)

        if serializer.is_valid():
            note = NoteRepository.create(
                owner=request.user,
                **serializer.validated_data
            )
            return Response(NoteSerializer(note).data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def get(self, request):
        query = request.GET.get('q')
        tag = request.GET.get('tag')

        if query or tag:
            notes = NoteRepository.search(query=query, tag=tag)
        else:
            notes = NoteRepository.get_all()

        serializer = NoteSerializer(notes, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = NoteSerializer(data=request.data)
        if serializer.is_valid():
            note = NoteRepository.create(**serializer.validated_data)
            return Response(NoteSerializer(note).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class NoteDetailAPIView(APIView):
    def get(self, request, note_id):
        note = NoteRepository.get_by_id(note_id)
        if not note:
            return Response({"error": "Not bulunamadı"}, status=status.HTTP_404_NOT_FOUND)

        serializer = NoteSerializer(note)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, note_id):
        note = NoteRepository.get_by_id(
        note_id=note_id,
        owner=request.user
    )

    

    def put(self, request, note_id):
        note = NoteRepository.get_by_id(note_id)
        if not note:
            return Response({"error": "Not bulunamadı"}, status=status.HTTP_404_NOT_FOUND)

        serializer = NoteSerializer(note, data=request.data, partial=True)
        if serializer.is_valid():
            updated_note = NoteRepository.update(note, **serializer.validated_data)
            return Response(NoteSerializer(updated_note).data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, note_id):
        note = NoteRepository.get_by_id(
        note_id=note_id,
        owner=request.user
    )
        if not note:
            return Response({"error": "Not bulunamadı"}, status=status.HTTP_404_NOT_FOUND)

        NoteRepository.delete(note)
        return Response({"message": "Not silindi"}, status=status.HTTP_200_OK)


@login_required
def home(request):
    query = request.GET.get("q", "").strip()
    tag = request.GET.get("tag", "").strip()
    sort = request.GET.get("sort", "newest").strip()

    notes = NoteRepository.search(
        owner=request.user,
        query=query,
        tag=tag,
        sort=sort
    )

    total_notes = NoteRepository.get_all(owner=request.user).count()

    context = {
        "notes": notes,
        "query": query,
        "tag": tag,
        "sort": sort,
        "total_notes": total_notes,
        "filtered_count": notes.count(),
    }

    return render(request, "notes/home.html", context)
    query = request.GET.get('q', '')
    notes = Note.objects.all().order_by('-created_at')

    if query:
        notes = Note.objects.filter(title__icontains=query).order_by('-created_at') | \
                Note.objects.filter(content__icontains=query).order_by('-created_at')

    return render(request, 'notes/home.html', {'notes': notes, 'query': query})

@login_required
@require_POST
def note_delete(request, note_id):
    """
    Kullanıcının kendisine ait bir notu silmesini sağlar.
    Silme işlemi sadece POST isteği ile yapılır.
    """

    note = NoteRepository.get_by_id(
        note_id=note_id,
        owner=request.user
    )

    if not note:
        messages.error(request, "Silinmek istenen not bulunamadı.")
        return redirect("home")

    note_title = note.title

    NoteRepository.delete(note)

    messages.success(
        request,
        f"'{note_title}' başlıklı not başarıyla silindi."
    )

    return redirect("home")

@login_required
def note_create(request):
    if request.method == "POST":
        form = NoteForm(request.POST, request.FILES, user=request.user)

        if form.is_valid():
            note = form.save(commit=False)
            note.owner = request.user
            note.save()
            form.save_m2m()

            messages.success(request, "Not başarıyla oluşturuldu.")
            return redirect("home")
    else:
        form = NoteForm(user=request.user)

    return render(request, "notes/note_form.html", {"form": form})

    if request.method == 'POST':
        form = NoteForm(request.POST, request.FILES)

        if form.is_valid():
            note = form.save(commit=False)
            note.owner = request.user
            note.save()

            messages.success(request, "Not başarıyla oluşturuldu.")
            return redirect('home')
    else:
        form = NoteForm()

    return render(request, 'notes/note_form.html', {'form': form})

@login_required
def note_detail(request, note_id):
    note = get_object_or_404(Note, id=note_id, owner=request.user)

    linked_notes = NoteRepository.get_linked_notes(
        note=note,
        owner=request.user
    )

    referenced_by_notes = NoteRepository.get_referenced_by_notes(
        note=note,
        owner=request.user
    )

    return render(
        request,
        "notes/note_detail.html",
        {
            "note": note,
            "linked_notes": linked_notes,
            "referenced_by_notes": referenced_by_notes,
        }
    )
    note = get_object_or_404(Note, id=note_id)
    return render(request, 'notes/note_detail.html', {'note': note})


def ai_generate_summary(request, note_id):
    note = get_object_or_404(Note, id=note_id)

    summary = generate_summary(note.content)

    if summary.startswith("Özet oluşturulurken hata oluştu"):
        messages.error(request, "Özet oluşturulurken bir hata oluştu.")
    else:
        note.summary = summary
        note.save()
        messages.success(request, "Özet başarıyla oluşturuldu.")

    return redirect('note-detail', note_id=note.id)


def ai_generate_tags(request, note_id):
    note = get_object_or_404(Note, id=note_id)

    tags = generate_tags(note.content)

    if tags.startswith("Etiket oluşturulurken hata oluştu"):
        messages.error(request, "Etiket oluşturulurken hata oluştu.")
    else:
        note.tags = tags
        note.save()
        messages.success(request, "Etiketler başarıyla oluşturuldu.")

    return redirect('note-detail', note_id=note.id)
class NoteDocumentUploadAPIView(APIView):
    """
    PDF/TXT dosyası yükleyerek otomatik not oluşturur.
    Çıkarılan metin Note.content alanına aktarılır.
    """

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        title = request.data.get("title")
        uploaded_file = request.FILES.get("file")

        if not title:
            return Response(
                {"error": "Başlık alanı zorunludur."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not uploaded_file:
            return Response(
                {"error": "PDF veya TXT dosyası yüklemelisiniz."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            extracted_text = DocumentTextExtractor.extract_text(uploaded_file)

            note = NoteRepository.create(
                owner=request.user,
                title=title,
                content=extracted_text
            )

            serializer = NoteSerializer(note)

            return Response(
                {
                    "message": "Dosya başarıyla nota dönüştürüldü.",
                    "note": serializer.data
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
                {"error": f"Dosya işlenirken hata oluştu: {str(error)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
class NoteAISummaryAPIView(APIView):
    """
    Kullanıcının kendisine ait bir not için AI destekli özet üretir.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, note_id):
        note = NoteRepository.get_by_id(note_id, owner=request.user)

        if not note:
            return Response(
                {"error": "Not bulunamadı."},
                status=status.HTTP_404_NOT_FOUND
            )

        summary = generate_summary(note.content)

        if summary.startswith("Özet oluşturulurken hata oluştu"):
            return Response(
                {"error": summary},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        note.summary = summary
        note.save(update_fields=["summary", "updated_at"])

        return Response(
            {
                "message": "Özet başarıyla oluşturuldu.",
                "summary": summary,
                "note": NoteSerializer(note).data
            },
            status=status.HTTP_200_OK
        )


class NoteAITagsAPIView(APIView):
    """
    Kullanıcının kendisine ait bir not için AI destekli etiket üretir.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, note_id):
        note = NoteRepository.get_by_id(note_id, owner=request.user)

        if not note:
            return Response(
                {"error": "Not bulunamadı."},
                status=status.HTTP_404_NOT_FOUND
            )

        tags = generate_tags(note.content)

        if tags.startswith("Etiket oluşturulurken hata oluştu"):
            return Response(
                {"error": tags},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        note.tags = tags
        note.save(update_fields=["tags", "updated_at"])

        return Response(
            {
                "message": "Etiketler başarıyla oluşturuldu.",
                "tags": tags,
                "note": NoteSerializer(note).data
            },
            status=status.HTTP_200_OK
        )            
        
class NoteLinkAPIView(APIView):
    """
    Kullanıcının kendi notları arasında bağlantı kurmasını sağlar.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, note_id):
        note = NoteRepository.get_by_id(note_id, owner=request.user)

        if not note:
            return Response(
                {"error": "Not bulunamadı."},
                status=status.HTTP_404_NOT_FOUND
            )

        linked_notes = NoteRepository.get_linked_notes(note, owner=request.user)
        referenced_by_notes = NoteRepository.get_referenced_by_notes(note, owner=request.user)

        return Response(
            {
                "linked_notes": NoteSerializer(linked_notes, many=True).data,
                "referenced_by": NoteSerializer(referenced_by_notes, many=True).data,
            },
            status=status.HTTP_200_OK
        )

    def post(self, request, note_id):
        target_note_id = request.data.get("target_note_id")

        if not target_note_id:
            return Response(
                {"error": "target_note_id alanı zorunludur."},
                status=status.HTTP_400_BAD_REQUEST
            )

        source_note = NoteRepository.get_by_id(note_id, owner=request.user)
        target_note = NoteRepository.get_by_id(target_note_id, owner=request.user)

        if not source_note or not target_note:
            return Response(
                {"error": "Not bulunamadı."},
                status=status.HTTP_404_NOT_FOUND
            )

        if source_note.id == target_note.id:
            return Response(
                {"error": "Bir not kendisine bağlanamaz."},
                status=status.HTTP_400_BAD_REQUEST
            )

        NoteRepository.add_link(source_note, target_note)

        return Response(
            {
                "message": "Not bağlantısı başarıyla oluşturuldu.",
                "note": NoteSerializer(source_note).data,
            },
            status=status.HTTP_200_OK
        )

    def delete(self, request, note_id):
        target_note_id = request.data.get("target_note_id")

        if not target_note_id:
            return Response(
                {"error": "target_note_id alanı zorunludur."},
                status=status.HTTP_400_BAD_REQUEST
            )

        source_note = NoteRepository.get_by_id(note_id, owner=request.user)
        target_note = NoteRepository.get_by_id(target_note_id, owner=request.user)

        if not source_note or not target_note:
            return Response(
                {"error": "Not bulunamadı."},
                status=status.HTTP_404_NOT_FOUND
            )

        NoteRepository.remove_link(source_note, target_note)

        return Response(
            {"message": "Not bağlantısı kaldırıldı."},
            status=status.HTTP_200_OK
        )