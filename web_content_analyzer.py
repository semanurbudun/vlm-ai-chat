# Semanur Büdün - 28.09.2026

import json
import requests

class WebContentAnalyzer:

    def __init__(self, model="qwen3:8b"):
        self.model = model
        self.url = "http://localhost:11434/api/generate"

    def analyze(
        self,
        object_name,
        keywords,
        page_title,
        page_content
    ):
        if not page_content:
            return {
                "summary": "",
                "key_points": []
            }

        keyword_text = ", ".join(keywords)

        # İçeriği gereksiz yere çok büyütme.
        content = page_content[:3000]

        prompt = f"""
Sen hızlı bir web araştırma asistanısın.

Ana obje:
{object_name}

Anahtar kelimeler:
{keyword_text}

Sayfa başlığı:
{page_title}

Sayfa içeriği:
{content}

Görev:

1. Sayfanın ana obje ile gerçekten ilgili olup olmadığını değerlendir.
2. İlgiliyse kısa Türkçe özet oluştur.
3. İlgiliyse en fazla 3 önemli bilgi çıkar.
4. İlgisizse bunu açıkça belirt.

Kurallar:

- Yalnızca verilen içeriği kullan.
- Bilgi uydurma.
- Ana obje ile ilgisiz bilgileri kullanma.
- Kısa cevap ver.
- Çıktı yalnızca JSON olsun.
- Markdown kullanma.

JSON formatı:

{{
    "relevant": true,
    "summary": "Kısa Türkçe özet",
    "key_points": [
        "Önemli bilgi 1",
        "Önemli bilgi 2",
        "Önemli bilgi 3"
    ]
}}

Eğer sayfa ana obje ile ilgili değilse:

{{
    "relevant": false,
    "summary": "",
    "key_points": []
}}
"""

        response = requests.post(
            self.url,
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "think": False,
                "format": "json",
                "options": {
                    "temperature": 0.1,
                    "num_predict": 220
                }
            },
            timeout=60
        )

        response.raise_for_status()

        data = response.json()

        raw_response = data["response"].strip()

        try:
            result = json.loads(raw_response)

        except json.JSONDecodeError:
            raise ValueError(
                "Qwen web içeriğini geçerli JSON "
                "olarak döndürmedi.\n"
                f"Model çıktısı:\n{raw_response}"
            )

        if "relevant" not in result:
            result["relevant"] = True

        if "summary" not in result:
            result["summary"] = ""

        if "key_points" not in result:
            result["key_points"] = []

        if not isinstance(result["key_points"], list):
            result["key_points"] = []

        return result
