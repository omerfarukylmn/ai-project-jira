from django.db.models import Q

from .models import Note


class NoteRepository:
    @staticmethod
    def get_all(owner=None, sort="newest"):
        notes = Note.objects.all()

        if owner is not None:
            notes = notes.filter(owner=owner)

        return NoteRepository._apply_sorting(notes, sort)

    @staticmethod
    def get_by_id(note_id, owner=None):
        notes = Note.objects.filter(id=note_id)

        if owner is not None:
            notes = notes.filter(owner=owner)

        return notes.first()

    @staticmethod
    def create(owner=None, **kwargs):
        return Note.objects.create(owner=owner, **kwargs)

    @staticmethod
    def update(note, **kwargs):
        for key, value in kwargs.items():
            setattr(note, key, value)

        note.save()
        return note

    @staticmethod
    def delete(note):
        note.delete()

    @staticmethod
    def search(owner=None, query=None, tag=None, sort="newest"):
        notes = Note.objects.all()

        if owner is not None:
            notes = notes.filter(owner=owner)

        if query:
            notes = notes.filter(
                Q(title__icontains=query) |
                Q(content__icontains=query) |
                Q(summary__icontains=query) |
                Q(tags__icontains=query)
            )

        if tag:
            notes = notes.filter(tags__icontains=tag)

        return NoteRepository._apply_sorting(notes, sort)

    @staticmethod
    def _apply_sorting(notes, sort):
        if sort == "oldest":
            return notes.order_by("created_at")

        if sort == "title_az":
            return notes.order_by("title")

        if sort == "title_za":
            return notes.order_by("-title")

        if sort == "updated":
            return notes.order_by("-updated_at")

        return notes.order_by("-created_at")
    
    @staticmethod
    def get_linkable_notes(owner, exclude_note_id=None):
        notes = Note.objects.filter(owner=owner)

        if exclude_note_id:
            notes = notes.exclude(id=exclude_note_id)

        return notes.order_by("-created_at")

    @staticmethod
    def add_link(source_note, target_note):
        source_note.linked_notes.add(target_note)
        return source_note

    @staticmethod
    def remove_link(source_note, target_note):
        source_note.linked_notes.remove(target_note)
        return source_note

    @staticmethod
    def get_linked_notes(note, owner=None):
        notes = note.linked_notes.all()

        if owner is not None:
            notes = notes.filter(owner=owner)

        return notes

    @staticmethod
    def get_referenced_by_notes(note, owner=None):
        notes = note.referenced_by.all()

        if owner is not None:
            notes = notes.filter(owner=owner)

        return notes