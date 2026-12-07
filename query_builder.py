# Semanur Büdün - 28.09.2026

from itertools import combinations

class QueryBuilder:

    GENERIC_KEYWORDS = {
        "object",
        "item",
        "thing",
        "product",
        "information",
        "info",
        "best",
        "new",
        "online",
        "official",
        "travel",
        "seyahat",
        "çanta",
        "bag",
    }

    def build(self, object_name, keywords, context_keywords=None, limit=None):
        """
        Görsel analizinden gelen ana obje ve son anahtar kelimelerden
        hedefli web arama sorguları oluşturur.

        Amaç:
        - Tek kelimelik/zayıf sorgular üretmemek
        - Ana objeyi sorguda korumak
        - Görsel özelliklerini birleştirmek
        - Anahtar kelimelerin HER BİRİNİN en az bir sorguda
          kullanılmasını sağlamak (tek başına ve ikili kombinasyon
          olarak) — böylece arama, sadece obje adıyla değil,
          anahtar kelimelerle de gerçekten yapılmış olur.

        context_keywords (opsiyonel):
            Sohbetteki BİR ÖNCEKİ turdan gelen obje/anahtar kelimeler.
            Verilirse, bağlamı sürdüren ek bir sorgu (mevcut obje +
            önceki turun en güçlü kelimesi) listeye eklenir.

        limit (opsiyonel):
            Döndürülecek maksimum sorgu sayısı. Verilmezse eski
            davranış korunur (bağlam varsa 4, yoksa 3). Çağıran taraf
            (main.py), yetersiz sonuç durumunda arama havuzunu
            genişletmek için daha büyük bir limit isteyebilir.
        """

        object_name = self._clean(object_name)

        if not object_name:
            return []

        cleaned_keywords = []

        for keyword in keywords:
            keyword = self._clean(keyword)

            if not keyword:
                continue

            if keyword.lower() == object_name.lower():
                continue

            if keyword.lower() in [
                existing.lower()
                for existing in cleaned_keywords
            ]:
                continue

            cleaned_keywords.append(keyword)

        strong_keywords = [
            keyword
            for keyword in cleaned_keywords
            if self._is_strong_keyword(keyword, object_name)
        ]

        if len(strong_keywords) < 2:
            strong_keywords = cleaned_keywords[:]

        candidates = []

        candidates.append(object_name)

        for keyword in strong_keywords:

            query = self._build_query(
                object_name,
                keyword
            )

            if query:
                candidates.append(query)

        for first, second in combinations(strong_keywords, 2):

            query = self._build_query(
                object_name,
                first,
                second
            )

            if query:
                candidates.append(query)


        unique_queries = []

        seen = set()

        for query in candidates:

            key = query.lower().strip()

            if key in seen:
                continue

            seen.add(key)
            unique_queries.append(query)

        if context_keywords:

            context_query = self._build_context_query(
                object_name,
                context_keywords
            )

            if context_query and context_query.lower() not in seen:
                seen.add(context_query.lower())
                unique_queries.append(context_query)

        if limit is not None:
            return unique_queries[:limit]

        return unique_queries[:4] if context_keywords else unique_queries[:3]

    def _build_context_query(self, object_name, context_keywords):
        """
        Önceki turdan gelen obje/keyword bilgisiyle, sohbetin
        bağlamını sürdüren tek bir ek sorgu üretir.
        Örn: önceki tur "sırt çantası" -> "aksesuar" idiyse ve şimdiki
        obje "el çantası" ise: "el çantası aksesuar" sorgusu üretilir.
        """

        cleaned = [
            self._clean(keyword)
            for keyword in context_keywords
            if self._clean(keyword)
        ]

        cleaned = [
            keyword for keyword in cleaned
            if keyword.lower() != object_name.lower()
        ]

        if not cleaned:
            return ""

        return f"{object_name} {cleaned[0]}"

    def _build_query(
        self,
        object_name,
        first_keyword,
        second_keyword=None
    ):
        parts = []

        object_lower = object_name.lower()

        parts.append(object_name)

        if object_lower not in first_keyword.lower():
            parts.append(first_keyword)

        if second_keyword:

            if (
                second_keyword.lower() != first_keyword.lower()
                and second_keyword.lower() not in object_lower
            ):
                parts.append(second_keyword)

        if len(parts) < 2:
            return ""

        return " ".join(parts)

    def _is_strong_keyword(self, keyword, object_name):
        """
        Web araması açısından bilgi taşıyan keywordleri seçer.
        """

        keyword_lower = keyword.lower().strip()
        object_lower = object_name.lower().strip()

        if keyword_lower == object_lower:
            return False

        if keyword_lower in self.GENERIC_KEYWORDS:
            return False

        if len(keyword_lower) < 3:
            return False

        return True

    def _clean(self, value):
        if value is None:
            return ""

        return " ".join(
            str(value).strip().split()
        )