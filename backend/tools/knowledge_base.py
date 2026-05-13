"""
Bilgi tabanı aracı.
Deprem hazırlık bilgileri, acil durum prosedürleri ve hayatta kalma bilgilerini sorgular.
"""

import json
import logging
import os

logger = logging.getLogger(__name__)

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "knowledge_base.json")


class KnowledgeBase:

    def __init__(self):
        try:
            with open(DATA_PATH, "r", encoding="utf-8") as f:
                self.data: dict = json.load(f)
            logger.info("Bilgi tabanı yüklendi: %d kategori", len(self.data))
        except Exception as e:
            logger.error("Bilgi tabanı yüklenirken hata: %s", e)
            self.data = {}

    def get_info(self, category: str) -> str:
        if category not in self.data:
            return f"'{category}' kategorisi bulunamadı. Mevcut kategoriler: {', '.join(self.data.keys())}"

        entry = self.data[category]
        title = entry["title"]
        items = entry["items"]
        lines = [title, "=" * len(title)]
        for i, item in enumerate(items, 1):
            lines.append(f"{i}. {item}")
        return "\n".join(lines)

    def search(self, query: str) -> str:
        query_words = query.lower().split()
        best_category = None
        best_score = 0

        for cat_key, cat_data in self.data.items():
            score = 0
            text = (cat_data["title"] + " " + " ".join(cat_data["items"])).lower()
            for word in query_words:
                if word in text:
                    score += text.count(word)
            if score > best_score:
                best_score = score
                best_category = cat_key

        if best_category is None:
            return "Aramanızla eşleşen bilgi bulunamadı."

        return self.get_info(best_category)

    def get_all_categories(self) -> list[str]:
        return list(self.data.keys())
