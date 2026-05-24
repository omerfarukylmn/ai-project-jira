import os
import requests


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL_NAME = os.getenv("OLLAMA_MODEL", "gemma3")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "120"))


class AIServiceError(Exception):
    """
    AI servis katmanında oluşan hataları temsil eder.
    """
    pass


def _call_ollama(prompt: str) -> str:
    """
    Ollama API'sine istek gönderen yardımcı fonksiyon.
    """

    if not prompt or not prompt.strip():
        raise AIServiceError("AI isteği için prompt boş olamaz.")

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
            },
            timeout=OLLAMA_TIMEOUT,
        )

        response.raise_for_status()
        data = response.json()

        result = data.get("response", "").strip()

        if not result:
            raise AIServiceError("Ollama boş cevap döndürdü.")

        return result

    except requests.exceptions.ConnectionError:
        raise AIServiceError(
            "Ollama servisine bağlanılamadı. Ollama çalışıyor mu kontrol edin."
        )

    except requests.exceptions.Timeout:
        raise AIServiceError(
            "Ollama isteği zaman aşımına uğradı."
        )

    except requests.exceptions.RequestException as error:
        raise AIServiceError(
            f"Ollama API isteğinde hata oluştu: {str(error)}"
        )

    except ValueError:
        raise AIServiceError(
            "Ollama cevabı JSON formatında okunamadı."
        )


def generate_summary(text: str) -> str:
    """
    Verilen metni Türkçe olarak özetler.
    """

    prompt = f"""
Aşağıdaki metni kısa, açık ve anlaşılır şekilde Türkçe özetle.

Kurallar:
- Ana fikri koru.
- Gereksiz tekrarları çıkar.
- Çok uzun yazma.
- Teknik terimler varsa sadeleştir.
- Cevabı sadece özet olarak döndür.

Metin:
{text}

Özet:
"""

    try:
        return _call_ollama(prompt)

    except AIServiceError as error:
        return f"Özet oluşturulurken hata oluştu: {str(error)}"


def generate_tags(text: str) -> str:
    """
    Metinle ilgili 4-6 adet Türkçe etiket üretir.
    """

    prompt = f"""
Aşağıdaki metin için en uygun 4 ila 6 kısa etiketi Türkçe olarak üret.

Kurallar:
- Sadece etiketleri ver.
- Açıklama yazma.
- Etiketleri virgülle ayır.
- Etiketler kısa ve anlaşılır olsun.
- Küçük harf kullan.

Metin:
{text}

Etiketler:
"""

    try:
        return _call_ollama(prompt)

    except AIServiceError as error:
        return f"Etiket oluşturulurken hata oluştu: {str(error)}"