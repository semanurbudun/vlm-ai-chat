# Semanur Büdün - 28.09.2026

import json
import os
from datetime import datetime


class ConversationStorage:

    def __init__(self, file_path="sohbet_gecmisi.json"):
        self.file_path = file_path

        if not os.path.isfile(self.file_path):
            self._write([])

    def _read(self):
        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                return json.load(file)

        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _write(self, data):
        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

    def save_entry(self, entry: dict) -> dict:
        """
        Bir tur boyunca elde edilen; obje ismi, anahtar kelimeler,
        kullanilan arama sorgulari ve kullaniciya gosterilen web
        arastirma sonuclarini (ozet + onemli bilgiler) tek bir kayit
        olarak dosyanin sonuna ekler.
        """

        data = self._read()

        entry = dict(entry)
        entry["timestamp"] = datetime.now().isoformat(timespec="seconds")

        data.append(entry)

        self._write(data)

        return entry

    def load_history(self):
        return self._read()

    def last_entry(self):
        data = self._read()
        return data[-1] if data else None
