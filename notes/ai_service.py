import os
import requests


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL_NAME = os.getenv("OLLAMA_MODEL", "gemma3")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "300"))
OLLAMA_NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "8192"))
OLLAMA_CHUNK_CHARS = int(os.getenv("OLLAMA_CHUNK_CHARS", "3500"))


class AIServiceError(Exception):
    """
    AI servis katmanında oluşan hataları temsil eder.
    """
    pass


def _normalize_text(text: str) -> str:
    """
    Metni AI servisine göndermeden önce sadeleştirir.
    Gereksiz boşlukları azaltır.
    """
    if not text:
        return ""

    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]

    return "\n".join(lines).strip()


def _split_text(text: str, chunk_size: int = OLLAMA_CHUNK_CHARS) -> list[str]:
    """
    Uzun metni daha küçük parçalara böler.
    Ollama context limitine takılmamak için kullanılır.
    """
    text = _normalize_text(text)

    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        # Cümle ortasından bölmemek için son noktaya kadar geri gitmeye çalışır.
        if end < len(text):
            last_dot = text.rfind(".", start, end)
            last_newline = text.rfind("\n", start, end)
            split_at = max(last_dot, last_newline)

            if split_at > start + 1000:
                end = split_at + 1

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start = end

    return chunks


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
                "options": {
                    "num_ctx": OLLAMA_NUM_CTX
                }
            },
            timeout=OLLAMA_TIMEOUT,
        )

        if response.status_code >= 400:
            raise AIServiceError(
                f"Ollama hata döndürdü. Status: {response.status_code}, Cevap: {response.text[:500]}"
            )

        data = response.json()
        result = data.get("response", "").strip()

        if not result:
            raise AIServiceError("Ollama boş cevap döndürdü.")

        return result

    except requests.exceptions.ConnectionError:
        raise AIServiceError(
            "Ollama servisine bağlanılamadı. Terminalde 'ollama serve' çalışıyor mu kontrol edin."
        )

    except requests.exceptions.Timeout:
        raise AIServiceError(
            "Ollama isteği zaman aşımına uğradı. Metin çok uzun olabilir veya model geç cevap veriyor olabilir."
        )

    except requests.exceptions.RequestException as error:
        raise AIServiceError(
            f"Ollama API isteğinde hata oluştu: {str(error)}"
        )

    except ValueError:
        raise AIServiceError(
            "Ollama cevabı JSON formatında okunamadı."
        )


def _summarize_single_chunk(text: str, index: int = 1, total: int = 1) -> str:
    """
    Tek bir metin parçasını özetler.
    """

    prompt = f"""
Aşağıdaki metin uzun bir dokümanın {index}/{total}. parçasıdır.

Bu parçayı kısa, açık ve anlaşılır şekilde Türkçe özetle.

Kurallar:
- Ana fikri koru.
- Gereksiz tekrarları çıkar.
- En fazla 5-6 cümle yaz.
- Teknik ifadeleri sadeleştir.
- Sadece özet metnini döndür.

Metin:
{text}

Özet:
"""

    return _call_ollama(prompt)


def _summarize_long_text(text: str) -> str:
    """
    Uzun metinleri parçalara bölerek özetler.
    Sonra parça özetlerinden genel bir final özet üretir.
    """

    chunks = _split_text(text)
    partial_summaries = []

    for index, chunk in enumerate(chunks, start=1):
        partial_summary = _summarize_single_chunk(
            text=chunk,
            index=index,
            total=len(chunks)
        )
        partial_summaries.append(partial_summary)

    combined_summaries = "\n\n".join(
        f"Parça {index + 1}: {summary}"
        for index, summary in enumerate(partial_summaries)
    )

    final_prompt = f"""
Aşağıda uzun bir dokümanın parça parça çıkarılmış özetleri yer almaktadır.

Bu parça özetlerini birleştirerek bütün doküman için tek, düzenli ve anlaşılır bir Türkçe özet oluştur.

Kurallar:
- Tekrarları çıkar.
- Ana konuyu net anlat.
- Çok uzun yazma.
- Madde madde yazmak uygunsa madde madde yaz.
- Sadece final özeti döndür.

Parça Özetleri:
{combined_summaries}

Final Özet:
"""

    return _call_ollama(final_prompt)


def generate_summary(text: str) -> str:
    """
    Verilen metni Türkçe olarak özetler.
    Uzun metinlerde chunk tabanlı özetleme yapar.
    """

    text = _normalize_text(text)

    if not text:
        return "Özet oluşturulurken hata oluştu: Not içeriği boş."

    try:
        if len(text) > OLLAMA_CHUNK_CHARS:
            return _summarize_long_text(text)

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

        return _call_ollama(prompt)

    except AIServiceError as error:
        return f"Özet oluşturulurken hata oluştu: {str(error)}"


def generate_tags(text: str) -> str:
    """
    Metinle ilgili 4-6 adet Türkçe etiket üretir.
    Uzun metinlerde ilk belirli kısmı kullanır.
    """

    text = _normalize_text(text)

    if not text:
        return "Etiket oluşturulurken hata oluştu: Not içeriği boş."

    # Etiket üretimi için tüm PDF'i göndermeye gerek yok.
    # İlk kısım genelde konu hakkında yeterli bilgi verir.
    shortened_text = text[:8000]

    prompt = f"""
Aşağıdaki metin için en uygun 4 ila 6 kısa etiketi Türkçe olarak üret.

Kurallar:
- Sadece etiketleri ver.
- Açıklama yazma.
- Etiketleri virgülle ayır.
- Etiketler kısa ve anlaşılır olsun.
- Küçük harf kullan.

Metin:
{shortened_text}

Etiketler:
"""

    try:
        return _call_ollama(prompt)

    except AIServiceError as error:
        return f"Etiket oluşturulurken hata oluştu: {str(error)}"