# Semanur Büdün - 28.09.2026

import base64
import requests
from bs4 import BeautifulSoup

from urllib.parse import (
    quote,
    urlparse,
    parse_qs,
    unquote
)

class WebSearch:

    def __init__(self):

        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/140.0 Safari/537.36"
            ),
            "Accept-Language": (
                "tr-TR,tr;q=0.9,en;q=0.8"
            )
        }

        self.session = requests.Session()

        self.session.headers.update(
            self.headers
        )

        self.blocked_domains = {
            "wikipedia.org",
            "google.com",
            "play.google.com",
            "apps.apple.com",
            "youtube.com",
            "youtu.be",
            "black-screen.space",
            "siyahekran.com.tr"
        }

        self.blocked_domain_parts = {
            "play.google.com",
            "apps.apple.com",
            "blackscreen",
            "black-screen",
            "siyahekran"
        }

        self.semantic_groups = {

            "suitcase": {
                "suitcase",
                "luggage",
                "travelbag",
                "valiz",
                "bavul",
                "bag",
                "canta",
                "çanta"
            },

            "backpack": {
                "backpack",
                "rucksack",
                "schoolbag",
                "knapsack",
                "sırtçantası",
                "sirtcantasi",
                "sırt",
                "sirt",
                "çanta",
                "canta"
            },

            "bag": {
                "bag",
                "bags",
                "handbag",
                "purse",
                "backpack",
                "suitcase",
                "luggage",
                "rucksack",
                "çanta",
                "canta",
                "çantalar",
                "cantalar",
                "valiz",
                "bavul"
            },

            "car": {
                "car",
                "vehicle",
                "automobile",
                "suv",
                "otomobil",
                "araba",
                "araç",
                "arac",
                "taşıt",
                "tasit"
            },

            "suv": {
                "suv",
                "crossover",
                "sportutility",
                "sportutilityvehicle",
                "arazi",
                "araziaracı",
                "araziaraci"
            },

            "phone": {
                "phone",
                "smartphone",
                "mobile",
                "telefon",
                "ceptelefonu",
                "cep"
            },

            "laptop": {
                "laptop",
                "notebook",
                "computer",
                "bilgisayar",
                "dizüstü",
                "dizustu"
            },


            "pizza": {
                "pizza",
                "pizzalar",
                "pizzeria",
                "pizzaci"
            },

            "sandwich": {
                "sandwich",
                "sandwiches",
                "sandvic",
                "sandvicler",
                "sandvicci",
                "tost",
                "tostu"
            },

            "hotdog": {
                "hotdog",
                "hotdogs",
                "sosisli",
                "sosislisandvic",
                "sosis"
            },

            "shoe": {
                "shoe",
                "shoes",
                "ayakkabi",
                "ayakkabilar",
                "sneaker",
                "sneakers"
            },

            "handbag": {
                "handbag",
                "purse",
                "elcantasi",
                "kadincantasi",
                "canta"
            }
        }

        self.generic_words = {
            "black",
            "white",
            "small",
            "large",
            "big",
            "new",
            "best",
            "travel",
            "online",
            "official",
            "product",
            "item",
            "thing",
            "object",
            "information",
            "info"
        }

    def search(
        self,
        query,
        max_results=5
    ):

        query = str(query).strip()

        if not query:
            return []

        results = self._search_bing(
            query,
            max_results
        )

        if results:
            return results


        simplified_queries = (
            self._build_fallback_queries(query)
        )

        for fallback_query in simplified_queries:

            if fallback_query.lower() == query.lower():
                continue

            results = self._search_bing(
                fallback_query,
                max_results
            )

            if results:
                return results


        results = self._search_duckduckgo(
            query,
            max_results
        )

        if results:
            return results

        for fallback_query in simplified_queries:

            results = self._search_duckduckgo(
                fallback_query,
                max_results
            )

            if results:
                return results

        return []

    def _build_fallback_queries(
        self,
        query
    ):

        words = self._query_words(query)

        if not words:
            return []

        main_topic = self._find_main_topic(query)

        if not main_topic:
            return []

        group_words = self.semantic_groups.get(
            main_topic,
            {main_topic}
        )

        # Sorgudaki ana konu kelimesini bul.
        anchor = main_topic

        for word in words:

            if word in group_words:
                anchor = word
                break

        fallbacks = []

        useful_words = []

        for word in words:

            if word == anchor:
                continue

            if word in self.generic_words:
                continue

            useful_words.append(word)

        if useful_words:

            fallback = (
                anchor
                + " "
                + " ".join(useful_words[:2])
            )

            fallbacks.append(fallback.strip())

        fallbacks.append(anchor)

        unique = []
        seen = set()

        for item in fallbacks:

            item = item.strip()
            key = item.lower()

            if not item:
                continue

            if key in seen:
                continue

            seen.add(key)
            unique.append(item)

        return unique[:2]


    def _decode_bing_url(
        self,
        url
    ):

        try:

            parsed = urlparse(url)

            query_params = parse_qs(parsed.query)

            encoded = query_params.get(
                "u",
                [None]
            )[0]

            if not encoded:
                return url

            encoded = unquote(encoded)

            if encoded.startswith("a1"):

                try:

                    encoded = encoded[2:]

                    padding = (
                        "=" * (-len(encoded) % 4)
                    )

                    decoded = base64.b64decode(
                        encoded + padding
                    ).decode(
                        "utf-8",
                        errors="ignore"
                    )

                    if decoded.startswith("http"):
                        return decoded

                except Exception:
                    pass

            if encoded.startswith("http"):
                return encoded

        except Exception:
            pass

        return url


    def _decode_duckduckgo_url(
        self,
        url
    ):

        try:

            parsed = urlparse(url)

            if (
                parsed.netloc
                and "duckduckgo.com" not in parsed.netloc
            ):
                return url

            query_params = parse_qs(parsed.query)

            encoded = query_params.get(
                "uddg",
                [None]
            )[0]

            if encoded:

                decoded = unquote(encoded)

                if decoded.startswith("http"):
                    return decoded

        except Exception:
            pass

        return url


    def _clean_url(
        self,
        url
    ):

        if not url:
            return ""

        url = self._decode_bing_url(url)
        url = self._decode_duckduckgo_url(url)

        return url.strip()

    def _is_blocked_domain(
        self,
        url
    ):

        try:

            hostname = urlparse(url).netloc.lower()
            hostname = hostname.split(":")[0]

            if hostname.startswith("www."):
                hostname = hostname[4:]

            for domain in self.blocked_domains:

                if (
                    hostname == domain
                    or hostname.endswith("." + domain)
                ):
                    return True

            for part in self.blocked_domain_parts:

                if part in hostname:
                    return True

        except Exception:

            return True

        return False


    def _normalize_text(
        self,
        text
    ):

        if not text:
            return ""

        text = str(text).lower()

        replacements = {
            "ç": "c",
            "ğ": "g",
            "ı": "i",
            "ö": "o",
            "ş": "s",
            "ü": "u"
        }

        for old, new in replacements.items():

            text = text.replace(old, new)

        return text


    def _query_words(
        self,
        query
    ):

        normalized = self._normalize_text(query)

        return [
            word
            for word in normalized.split()
            if len(word) >= 3
        ]

    def _find_main_topic(
        self,
        query
    ):

        words = self._query_words(query)

        if not words:
            return None

        priority = [
            "backpack",
            "suitcase",
            "suv",
            "car",
            "laptop",
            "phone",
            "sandwich",
            "hotdog",
            "pizza",
            "shoe",
            "handbag",
            "bag"
        ]

        for group_name in priority:

            group_words = self.semantic_groups.get(
                group_name,
                set()
            )

            for word in words:

                if word in group_words:

                    # "bag" grubuna backpack/suitcase
                    # nedeniyle yanlış düşmeyi önle.
                    if (
                        group_name == "bag"
                        and word in {
                            "backpack",
                            "suitcase",
                            "luggage"
                        }
                    ):
                        continue

                    return group_name

        return max(words, key=len)

    def _topic_matches(
        self,
        main_topic,
        text
    ):

        if not main_topic:
            return False

        normalized_text = self._normalize_text(text)

        group_words = self.semantic_groups.get(
            main_topic,
            {main_topic}
        )

        for word in group_words:

            if word in normalized_text:
                return True

        return False


    def _calculate_relevance(
        self,
        query,
        title,
        description,
        url
    ):

        query_words = self._query_words(query)

        if not query_words:
            return 0

        title_text = self._normalize_text(title)
        description_text = self._normalize_text(description)
        url_text = self._normalize_text(url)

        main_topic = self._find_main_topic(query)

        if not main_topic:
            return 0


        topic_title = self._topic_matches(
            main_topic,
            title_text
        )

        topic_description = self._topic_matches(
            main_topic,
            description_text
        )

        topic_url = self._topic_matches(
            main_topic,
            url_text
        )

        if not (
            topic_title
            or topic_description
            or topic_url
        ):
            return 0

        score = 0

        if topic_title:
            score += 15

        elif topic_description:
            score += 9

        elif topic_url:
            score += 5

        matched_words = 0
        useful_matches = 0

        for word in query_words:

            if word in title_text:

                matched_words += 1

                if word not in self.generic_words:
                    useful_matches += 1

                score += 4

            elif word in description_text:

                matched_words += 1

                if word not in self.generic_words:
                    useful_matches += 1

                score += 2

            elif word in url_text:

                matched_words += 1

                if word not in self.generic_words:
                    useful_matches += 1

                score += 1



        if matched_words >= 2:
            score += 3

        if matched_words >= 3:
            score += 3


        if useful_matches >= 1:
            score += 3

        if useful_matches >= 2:
            score += 4


        normalized_query = self._normalize_text(query)

        if normalized_query in title_text:
            score += 8

        normalized_title_words = title_text.split()

        if (
            normalized_title_words
            and all(
                word in self.generic_words
                for word in normalized_title_words
                if len(word) >= 3
            )
        ):
            score -= 10

        return max(score, 0)

    def _filter_and_rank(
        self,
        query,
        results,
        max_results
    ):

        ranked = []
        seen_urls = set()

        for result in results:

            title = str(
                result.get("title", "")
            ).strip()

            url = self._clean_url(
                result.get("url", "")
            )

            description = str(
                result.get("description", "")
            ).strip()

            if not url:
                continue

            if self._is_blocked_domain(url):
                continue

            normalized_url = url.lower()

            if normalized_url in seen_urls:
                continue

            seen_urls.add(normalized_url)

            score = self._calculate_relevance(
                query,
                title,
                description,
                url
            )

            if score <= 0:
                continue

            ranked.append({
                "title": title,
                "url": url,
                "description": description,
                "score": score
            })

        ranked.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        return [
            {
                "title": item["title"],
                "url": item["url"],
                "description": item["description"]
            }
            for item in ranked[:max_results]
        ]

    def _search_bing(
        self,
        query,
        max_results
    ):

        try:

            url = (
                "https://www.bing.com/search?q="
                + quote(query)
                + "&count=20"
            )

            response = self.session.get(
                url,
                timeout=15
            )

            response.raise_for_status()

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            candidates = []

            for item in soup.select("li.b_algo"):

                link = item.select_one("h2 a")

                if not link:
                    continue

                title = link.get_text(" ", strip=True)
                href = link.get("href", "")

                description_element = (
                    item.select_one(".b_caption p")
                )

                description = ""

                if description_element:

                    description = (
                        description_element.get_text(
                            " ",
                            strip=True
                        )
                    )

                candidates.append({
                    "title": title,
                    "url": href,
                    "description": description
                })

            return self._filter_and_rank(
                query,
                candidates,
                max_results
            )

        except Exception:
            return []


    def _search_duckduckgo(
        self,
        query,
        max_results
    ):

        try:

            url = (
                "https://html.duckduckgo.com/html/?q="
                + quote(query)
            )

            response = self.session.get(
                url,
                timeout=15
            )

            response.raise_for_status()

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            candidates = []

            for result in soup.select(".result"):

                link = result.select_one(".result__a")

                if not link:
                    continue

                title = link.get_text(" ", strip=True)
                href = link.get("href", "")

                description_element = (
                    result.select_one(".result__snippet")
                )

                description = ""

                if description_element:

                    description = (
                        description_element.get_text(
                            " ",
                            strip=True
                        )
                    )

                candidates.append({
                    "title": title,
                    "url": href,
                    "description": description
                })

            return self._filter_and_rank(
                query,
                candidates,
                max_results
            )

        except Exception:
            return []