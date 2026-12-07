# Semanur Büdün - 28.09.2026

import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs, unquote

class WebPageReader:

    def __init__(self):
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/140.0 Safari/537.36"
            )
        }

    def clean_url(self, url):
        """
        DuckDuckGo yönlendirme URL'sini gerçek URL'ye çevirir.
        """

        if url.startswith("//"):
            url = "https:" + url

        parsed = urlparse(url)

        if "duckduckgo.com" in parsed.netloc:
            query = parse_qs(parsed.query)

            if "uddg" in query:
                return unquote(query["uddg"][0])

        return url

    def read(self, url):
        """
        Web sayfasını indirir ve ana metin içeriğini çıkarır.
        """

        real_url = self.clean_url(url)

        response = requests.get(
            real_url,
            headers=self.headers,
            timeout=15
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        for element in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "form"
        ]):
            element.decompose()

        text = soup.get_text(
            " ",
            strip=True
        )

        text = " ".join(text.split())
        text = text[:5000]

        return {
            "url": real_url,
            "title": soup.title.get_text(
                strip=True
            ) if soup.title else "",
            "content": text
        }