from django import forms

from .document_service import DocumentTextExtractor
from .models import Note


class NoteForm(forms.ModelForm):
    document_file = forms.FileField(
        required=False,
        label="PDF/TXT Dosyası",
        help_text="İstersen PDF veya TXT dosyası yükleyerek not içeriğini otomatik doldurabilirsin.",
        widget=forms.ClearableFileInput(attrs={
            "accept": ".pdf,.txt"
        })
    )

    linked_notes = forms.ModelMultipleChoiceField(
        queryset=Note.objects.none(),
        required=False,
        label="Bağlantılı Notlar",
        widget=forms.SelectMultiple(attrs={
            "size": "5"
        }),
        help_text="Bu notla ilişkili diğer notları seçebilirsiniz."
    )

    class Meta:
        model = Note
        fields = [
            "title",
            "content",
            "document_file",
            "summary",
            "tags",
            "linked_notes",
        ]
        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Not başlığını giriniz"
            }),
            "content": forms.Textarea(attrs={
                "placeholder": "Not içeriğini yazınız veya PDF/TXT dosyası yükleyiniz",
                "rows": 8
            }),
            "summary": forms.Textarea(attrs={
                "placeholder": "İsteğe bağlı kısa özet giriniz",
                "rows": 4
            }),
            "tags": forms.TextInput(attrs={
                "placeholder": "Örn: django, yapay zekâ, proje"
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["content"].required = False

        if user is not None:
            queryset = Note.objects.filter(owner=user).order_by("-created_at")

            if self.instance and self.instance.pk:
                queryset = queryset.exclude(id=self.instance.pk)

            self.fields["linked_notes"].queryset = queryset

    def clean(self):
        cleaned_data = super().clean()

        content = cleaned_data.get("content")
        document_file = cleaned_data.get("document_file")

        if not content and not document_file:
            raise forms.ValidationError(
                "Not içeriği yazmalı veya PDF/TXT dosyası yüklemelisiniz."
            )

        if document_file:
            try:
                extracted_text = DocumentTextExtractor.extract_text(document_file)
                cleaned_data["content"] = extracted_text
            except ValueError as error:
                raise forms.ValidationError(str(error))

        return cleaned_data