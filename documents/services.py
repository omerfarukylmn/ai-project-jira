import os
from typing import Tuple

from pypdf import PdfReader


class DocumentTextExtractor:
    """
    Dosya içeriğinden metin çıkarma işlemlerini yönetir.
    TXT dosyaları doğrudan okunur.
    PDF dosyaları pypdf ile okunur.
    """

    @staticmethod
    def get_file_type(filename: str) -> str:
        extension = os.path.splitext(filename)[1].lower()

        if extension == ".pdf":
            return "pdf"

        if extension == ".txt":
            return "txt"

        raise ValueError("Sadece PDF ve TXT dosyaları desteklenmektedir.")

    @staticmethod
    def extract_text(uploaded_file, file_type: str) -> str:
        if file_type == "txt":
            return DocumentTextExtractor._extract_txt(uploaded_file)

        if file_type == "pdf":
            return DocumentTextExtractor._extract_pdf(uploaded_file)

        raise ValueError("Desteklenmeyen dosya türü.")

    @staticmethod
    def _extract_txt(uploaded_file) -> str:
        uploaded_file.seek(0)
        content = uploaded_file.read()

        if isinstance(content, bytes):
            return content.decode("utf-8", errors="ignore")

        return str(content)

    @staticmethod
    def _extract_pdf(uploaded_file) -> str:
        uploaded_file.seek(0)

        reader = PdfReader(uploaded_file)
        text_parts = []

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

        return "\n".join(text_parts).strip()