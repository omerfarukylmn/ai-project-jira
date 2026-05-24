from django.db.models import Q

from .models import Note


class NoteRepository:
    @staticmethod
    def get_all(owner=None):
        notes = Note.objects.all()

        if owner is not None:
            notes = notes.filter(owner=owner)

        return notes.order_by("-created_at")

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
    def search(owner=None, query=None, tag=None):
        notes = Note.objects.all()

        if owner is not None:
            notes = notes.filter(owner=owner)

        if query:
            notes = notes.filter(
                Q(title__icontains=query) |
                Q(content__icontains=query)
            )

        if tag:
            notes = notes.filter(tags__icontains=tag)

        return notes.order_by("-created_at")