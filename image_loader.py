# Semanur Büdün - 28.09.2026

import os
import uuid
import requests
from urllib.parse import urlparse


class ImageLoadError(Exception):
    """Gecersiz/okunamayan gorsel adresi durumunda firlatilir."""
    pass


class ImageLoader:

    VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".gif", ".tiff"}
    DOWNLOAD_DIR = "downloaded_images"

    def __init__(self):
        os.makedirs(self.DOWNLOAD_DIR, exist_ok=True)

    def resolve(self, path_or_url: str) -> str:
        value = (path_or_url or "").strip().strip('"').strip("'")

        if not value:
            raise ImageLoadError("Bos bir adres girdiniz.")

        parsed = urlparse(value)

        if parsed.scheme in ("http", "https"):
            return self._download(value)

        return self._resolve_local(value)

    def _resolve_local(self, path: str) -> str:
        if not os.path.isfile(path):
            raise ImageLoadError(f"Dosya bulunamadi: {path}")

        extension = os.path.splitext(path)[1].lower()

        if extension not in self.VALID_EXTENSIONS:
            raise ImageLoadError(
                f"Desteklenmeyen dosya uzantisi: '{extension}'. "
                f"Desteklenen uzantilar: {', '.join(sorted(self.VALID_EXTENSIONS))}"
            )

        return path

    def _download(self, url: str) -> str:
        try:
            response = requests.get(
                url,
                timeout=20,
                headers={"User-Agent": "Mozilla/5.0"}
            )
            response.raise_for_status()

        except requests.RequestException as error:
            raise ImageLoadError(f"Gorsel indirilemedi: {error}")

        content_type = response.headers.get("Content-Type", "")

        extension = self._extension_from_content_type(content_type)

        if not extension:
            extension = os.path.splitext(urlparse(url).path)[1].lower()

        if extension not in self.VALID_EXTENSIONS:
            raise ImageLoadError(
                "Verilen URL gecerli bir gorsel dosyasina (JPG, PNG, vb.) isaret etmiyor."
            )

        filename = f"{uuid.uuid4().hex}{extension}"
        local_path = os.path.join(self.DOWNLOAD_DIR, filename)

        with open(local_path, "wb") as file:
            file.write(response.content)

        return local_path

    def _extension_from_content_type(self, content_type: str) -> str:
        if "image" not in content_type:
            return ""

        subtype = content_type.split("/")[-1].split(";")[0].strip().lower()

        if subtype == "jpeg":
            return ".jpg"

        extension = "." + subtype

        return extension if extension in self.VALID_EXTENSIONS else ""