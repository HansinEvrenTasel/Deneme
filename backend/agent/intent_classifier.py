"""
Niyet sınıflandırıcı.
Kullanıcı mesajını analiz ederek hangi kategoriye ait olduğunu belirler.
"""


def _normalize(text: str) -> str:
    replacements = {"ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u",
                    "Ç": "c", "Ğ": "g", "İ": "i", "Ö": "o", "Ş": "s", "Ü": "u"}
    for tr_char, ascii_char in replacements.items():
        text = text.replace(tr_char, ascii_char)
    return text.lower()


INTENT_KEYWORDS = {
    "emergency_plan": ["pdf", "belge olustur", "plan indir", "pdf plan", "acil durum plani olustur"],
    "bag_management": ["canta", "malzeme", "eksik", "kontrol et", "liste"],
    "earthquake_query": ["son deprem", "sarsinti", "kac siddet", "deprem oldu"],
    "location_info": ["hastane", "eczane", "toplanma", "yakin", "nerede"],
    "education": ["ne yapmali", "ne yapmaliyim", "yapmaliyim", "ne yapilir", "nasil yapilir",
                   "ne yaparim", "ne yapayim", "yapmaliyiz", "ogret", "acikla", "yapilacaklar",
                   "plan yap", "planlama yap", "hazirlik yap", "buna gore", "tavsiye",
                   "apartman", "kat", "bina", "ev", "havuz", "deniz", "sahil", "araba",
                   "okul", "metro", "avm", "asansor", "mutfak", "banyo"],
    "drill_simulation": ["tatbikat", "simulasyon", "senaryo", "test et"],
    "family_management": ["aile", "uye ekle", "kisi ekle", "profil"],
    "calculation": ["hesapla", "ne kadar", "kac litre", "kac kalori", "minimum"],
    "general_chat": [],
}

COMPOUND_RULES = [
    ({"deprem", "ne yapmali"}, "education"),
    ({"deprem", "yapilacak"}, "education"),
    ({"deprem", "aninda"}, "education"),
    ({"deprem", "sirasinda"}, "education"),
    ({"deprem", "sonrasi"}, "education"),
    ({"deprem", "hazirlik"}, "education"),
    ({"plan", "yap"}, "education"),
    ({"planlama", "yap"}, "education"),
    ({"gore", "plan"}, "education"),
    ({"yapmali"}, "education"),
    ({"ne yapayim"}, "education"),
    ({"deprem", "olursa"}, "education"),
]


class IntentClassifier:

    def classify(self, message: str) -> str:
        lower = _normalize(message)

        for required_words, intent in COMPOUND_RULES:
            if all(w in lower for w in required_words):
                return intent

        best_intent = "general_chat"
        best_score = 0

        for intent, keywords in INTENT_KEYWORDS.items():
            score = 0
            for kw in keywords:
                if kw in lower:
                    score += len(kw)
            if score > best_score:
                best_score = score
                best_intent = intent

        return best_intent
