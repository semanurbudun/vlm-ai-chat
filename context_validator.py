# Semanur Büdün - 28.09.2026

import json
import requests


class ContextValidator:

    def __init__(self, model="qwen3:8b"):
        self.model = model
        self.url = "http://localhost:11434/api/generate"

    def is_relevant(self, previous_object, current_object):
        """
        Önceki turun ana objesi ile şimdiki obje arasında, arama
        bağlamını sürdürmeye değer, ANLAMLI bir kategori ilişkisi
        olup olmadığını döndürür (True / False).

        Örnek İLİŞKİLİ: "sırt çantası" -> "el çantası" (ikisi de çanta)
        Örnek İLİŞKİSİZ: "araba" -> "pizza" (kategorik bağlantı yok)
        """

        previous_object = (previous_object or "").strip()
        current_object = (current_object or "").strip()

        if not previous_object or not current_object:
            return False

        if previous_object.lower() == current_object.lower():
            return True

        prompt = f"""
Sen bir kategori ilişki kontrol asistanısın.

Önceki turda tespit edilen obje: {previous_object}
Şimdiki turda tespit edilen obje: {current_object}

Görev:
Bu iki obje GENEL KATEGORİ açısından (ör. ikisi de bir çanta türü,
ikisi de bir yiyecek, ikisi de bir elektronik cihaz gibi) birbiriyle
anlamlı biçimde İLİŞKİLİ mi?

Aralarında hiçbir mantıklı kategorik bağlantı yoksa (ör. "araba" ile
"pizza", "ayakkabı" ile "cep telefonu") bunu İLİŞKİSİZ kabul et.

Sadece JSON döndür, açıklama ekleme, markdown kullanma.

JSON formatı:
{{"iliskili": true}}

veya

{{"iliskili": false}}
"""

        try:
            response = requests.post(
                self.url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "think": False,
                    "format": "json",
                    "options": {
                        "temperature": 0.0,
                        "num_predict": 50
                    }
                },
                timeout=30
            )

            response.raise_for_status()

            data = response.json()

            raw_response = data["response"].strip()

            result = json.loads(raw_response)

            return bool(result.get("iliskili", False))

        except Exception:
            return False
