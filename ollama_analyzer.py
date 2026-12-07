# Semanur Büdün - 28.09.2026

import base64
import json
import requests


class OllamaAnalyzer:

    MAX_ATTEMPTS = 2

    def __init__(
        self,
        vision_model="qwen2.5vl:3b",
        text_model="qwen3:8b"
    ):
        self.vision_model = vision_model
        self.text_model = text_model
        self.url = "http://localhost:11434/api/generate"

    def analyze(self, detections, image_path):

        if not detections:
            return {
                "object": None,
                "visual_description": "",
                "keywords": [],
                "search_queries": [],
                "suggestions": []
            }

        main_detection = max(
            detections,
            key=lambda item: item["confidence"]
        )

        yolo_object = main_detection["object"]

        best_per_class = {}

        for detection in detections:
            name = detection["object"]
            confidence = detection["confidence"]

            if name not in best_per_class or confidence > best_per_class[name]:
                best_per_class[name] = confidence

        objects = [
            f"{name} (%{confidence * 100:.1f})"
            for name, confidence in sorted(
                best_per_class.items(),
                key=lambda item: item[1],
                reverse=True
            )
        ]

        detection_text = ", ".join(objects)

        with open(image_path, "rb") as image_file:
            image_base64 = base64.b64encode(
                image_file.read()
            ).decode("utf-8")

        prompt = f"""
Görüntüyü dikkatlice incele.

YOLO tespitleri (birden fazla obje görülebilir, sadece ön planda
öne çıkan ANA obje ile ilgilen):
{detection_text}

YOLO ana tespit:
{yolo_object}

Görev:

1. Görüntüdeki ÖN PLANDAKİ ANA nesnenin GERÇEK türünü belirle.
YOLO yanlışsa görüntüye göre düzelt.

2. Ana nesneyi konu alan, TEK ve AKICI bir cümlelik görsel açıklama
yaz.

3. Tam 5 farklı keyword üret. Bu keyword'ler ANA NESNENİN
kategorisini, mutfağını/türünü, malzemesini veya kullanım amacını
tanımlamalıdır.

KEYWORD'LERDE KESİNLİKLE KULLANILMAYACAK ŞEYLER (yasak):
- Sahnedeki/arka plandaki diğer nesneler: masa, tahta, tepsi, tabak,
  bardak, çatal, bıçak, peçete, duvar, zemin, tezgah gibi.
- Ana nesneden TAMAMEN FARKLI bir nesnenin/yemeğin adı.
- İnsan, el, kişi gibi sahnedeki kişilerle ilgili ifadeler.
- Anlamsız veya birbiriyle ilgisiz iki kelimenin birleştirilmesiyle
  oluşan uydurma tabirler.
- "black", "small", "travel", "object" gibi tek başına anlam
  taşımayan genel kelimeler.

4. Tam 3 farklı web arama sorgusu üret.

5. Tam 3 araştırma önerisi üret.

Diğer kurallar:

- Görüntüde olmayan bilgileri uydurma.
- Görünen marka/logo okunabiliyorsa kullan.
- Görünmeyen marka/model uydurma.
- Rengi görüntüye göre belirle.
- Keyword ve sorgular ana nesneyle anlamlı ilişkili olsun.
- Doğal Türkçe web sorguları tercih et.
- SADECE JSON döndür.

JSON:

{{
    "object": "ana nesne",
    "visual_description": "kısa açıklama",
    "keywords": [
        "keyword 1",
        "keyword 2",
        "keyword 3",
        "keyword 4",
        "keyword 5"
    ],
    "search_queries": [
        "sorgu 1",
        "sorgu 2",
        "sorgu 3"
    ],
    "suggestions": [
        "öneri 1",
        "öneri 2",
        "öneri 3"
    ]
}}
"""

        result = self._generate_with_retry(prompt, image_base64)

        if "object" not in result or not str(result.get("object", "")).strip():
            raise ValueError(
                "Qwen çıktısında 'object' alanı bulunamadı."
            )

        result.setdefault("visual_description", "")
        result.setdefault("keywords", [])
        result.setdefault("search_queries", [])
        result.setdefault("suggestions", [])

        detected_object = str(
            result.get("object", "")
        ).strip()

        if not detected_object:
            detected_object = yolo_object

        result["object"] = detected_object

        if not isinstance(result["keywords"], list):
            result["keywords"] = []

        unique_keywords = []
        seen_keywords = set()

        for keyword in result["keywords"]:

            keyword = str(keyword).strip()

            if not keyword:
                continue

            key = keyword.lower()

            if key in seen_keywords:
                continue

            seen_keywords.add(key)
            unique_keywords.append(keyword)

        result["keywords"] = unique_keywords[:5]

        if not isinstance(result["search_queries"], list):
            result["search_queries"] = []

        unique_queries = []
        seen_queries = set()

        for query in result["search_queries"]:

            query = str(query).strip()

            if not query:
                continue

            key = query.lower()

            if key in seen_queries:
                continue

            seen_queries.add(key)
            unique_queries.append(query)

        result["search_queries"] = unique_queries[:3]

        if not isinstance(result["suggestions"], list):
            result["suggestions"] = []

        unique_suggestions = []
        seen_suggestions = set()

        for suggestion in result["suggestions"]:

            suggestion = str(suggestion).strip()

            if not suggestion:
                continue

            key = suggestion.lower()

            if key in seen_suggestions:
                continue

            seen_suggestions.add(key)
            unique_suggestions.append(suggestion)

        result["suggestions"] = unique_suggestions[:3]

        return result

    def _generate_with_retry(self, prompt, image_base64):

        last_error = None

        for attempt in range(1, self.MAX_ATTEMPTS + 1):

            try:
                raw_response = self._call_model(
                    prompt,
                    image_base64,
                    attempt
                )

                return self._parse_json(raw_response)

            except (RuntimeError, ValueError) as error:
                last_error = error
                # Kullanıcıya tekrar deneme uyarısı GÖSTERİLMEZ;
                # sessizce yeniden denenir.

        raise last_error

    def _call_model(self, prompt, image_base64, attempt):

        repeat_penalty = 1.3 + (0.2 * (attempt - 1))
        temperature = max(0.0, 0.15 - (0.15 * (attempt - 1)))

        response = requests.post(
            self.url,
            json={
                "model": self.vision_model,
                "prompt": prompt,
                "images": [image_base64],
                "stream": False,
                "format": "json",
                "options": {
                    "temperature": temperature,
                    "num_predict": 600,
                    "num_ctx": 8192,
                    "repeat_penalty": repeat_penalty,
                    "repeat_last_n": 64
                }
            },
            timeout=180
        )

        if response.status_code != 200:
            raise RuntimeError(
                "Ollama görüntü analizi başarısız."
            )

        data = response.json()

        raw_response = data.get("response", "").strip()

        if not raw_response:
            raise ValueError(
                "Ollama boş cevap döndürdü."
            )

        return raw_response

    def _parse_json(self, raw_response):

        try:
            return json.loads(raw_response)

        except json.JSONDecodeError:

            cleaned = raw_response

            if cleaned.startswith("```"):

                cleaned = cleaned.replace(
                    "```json",
                    "",
                    1
                )

                cleaned = cleaned.replace(
                    "```",
                    ""
                )

                cleaned = cleaned.strip()

            try:
                return json.loads(cleaned)

            except json.JSONDecodeError:
                raise ValueError(
                    "Vision model geçerli JSON üretmedi."
                )