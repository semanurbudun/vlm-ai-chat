# Semanur Büdün - 28.09.2026

import json
import requests


class KeywordValidator:

    def __init__(self, model="qwen3:8b"):
        self.model = model
        self.url = "http://localhost:11434/api/generate"

    def filter(self, object_name, description, keywords):
        """
        Verilen keyword listesini süzer.

        Döndürür: (kept, removed)
            kept    -> ana nesneyle gerçekten ilgili kabul edilen kelimeler
            removed -> ilgisiz bulunup elenen kelimeler (şeffaflık için)
        """

        if not keywords:
            return keywords, []

        keyword_list_text = "\n".join(f"- {keyword}" for keyword in keywords)

        prompt = f"""
Sen bir kalite kontrol asistanısın.

Tespit edilen ana nesne: {object_name}
Görsel açıklaması: {description}

Aşağıdaki aday anahtar kelime listesini incele:
{keyword_list_text}

Görev:
Sadece "{object_name}" nesnesinin kategorisini, mutfağını/türünü,
malzemesini veya kullanım amacını GERÇEKTEN tanımlayan kelimeleri
kabul et. Şu durumlarda kelimeyi ELE (kabul etme):

- Başka/farklı bir nesnenin veya yemeğin adıysa. Örnek: ana nesne
  "pizza" ise "hamburger", "lahmacun", "makarna" gibi FARKLI bir
  yemek adı kabul EDİLMEZ.
- Sahnedeki arka plan/ortam öğesiyse (masa, tabak, duvar, tepsi vb).
- Anlamsız veya uydurma bir ifadeyse.

Sadece geçerli (kabul edilen) kelimeleri JSON içinde döndür.
Açıklama ekleme, sadece JSON döndür.

JSON formatı:
{{"kabul_edilen": ["kelime1", "kelime2"]}}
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
                        "num_predict": 200
                    }
                },
                timeout=60
            )

            response.raise_for_status()

            data = response.json()

            raw_response = data["response"].strip()

            result = json.loads(raw_response)

            accepted = result.get("kabul_edilen", [])

            if not isinstance(accepted, list):
                accepted = []

        except Exception:
            return keywords, []

        accepted_lower = {
            str(keyword).strip().lower()
            for keyword in accepted
        }

        kept = [
            keyword for keyword in keywords
            if keyword.strip().lower() in accepted_lower
        ]

        removed = [
            keyword for keyword in keywords
            if keyword.strip().lower() not in accepted_lower
        ]

        if not kept:
            return keywords, []

        return kept, removed
