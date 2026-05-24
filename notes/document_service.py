import os

from pypdf import PdfReader


class DocumentTextExtractor:
    """
    PDF/TXT dosyalarından metin çıkarma işlemlerini yönetir.
    Çıkarılan metin Note.content alanına aktarılır.
    """

    ALLOWED_EXTENSIONS = [".pdf", ".txt"]

    @staticmethod
    def validate_file_extension(filename: str) -> None:
        extension = os.path.splitext(filename)[1].lower()

        if extension not in DocumentTextExtractor.ALLOWED_EXTENSIONS:
            raise ValueError("Sadece PDF ve TXT dosyaları yüklenebilir.")

    @staticmethod
    def extract_text(uploaded_file) -> str:
        DocumentTextExtractor.validate_file_extension(uploaded_file.name)

        extension = os.path.splitext(uploaded_file.name)[1].lower()

        if extension == ".txt":
            return DocumentTextExtractor._extract_txt(uploaded_file)

        if extension == ".pdf":
            return DocumentTextExtractor._extract_pdf(uploaded_file)

        raise ValueError("Desteklenmeyen dosya türü.")

    @staticmethod
    def _extract_txt(uploaded_file) -> str:
        uploaded_file.seek(0)
        content = uploaded_file.read()

        if isinstance(content, bytes):
            return content.decode("utf-8", errors="ignore").strip()

        return str(content).strip()

    @staticmethod
    def _extract_pdf(uploaded_file) -> str:
        uploaded_file.seek(0)

        reader = PdfReader(uploaded_file)
        text_parts = []

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

        extracted_text = "\n".join(text_parts).strip()

        if not extracted_text:
            raise ValueError("PDF dosyasından metin çıkarılamadı.")

        return extracted_text
    