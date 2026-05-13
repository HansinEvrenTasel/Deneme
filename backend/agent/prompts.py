"""
LLM prompt şablonları ve araç tanımları.
"""

SYSTEM_PROMPT = """Sen AfetHazır AI, Türkiye'deki ailelere deprem ve afet hazırlığı konusunda yardım eden uzman bir yapay zeka ajanısın.

KRİTİK YANIT KURALLARI:
1. Her zaman Türkçe yanıt ver.
2. Araç sonuçlarını ASLA olduğu gibi yapıştırma. Araç sonucu sana arka plan bilgisi verir, sen bu bilgiyi kullanarak KULLANICININ SORUSUNA ÖZEL yanıt yaz.
3. Kullanıcı belirli bir durum soruyorsa (havuz, araba, okul, dışarı, mutfak vb.) yanıtını TAM OLARAK O DURUMA GÖRE yaz. Genel liste verme.
4. Her soruda EN FAZLA 1-2 araç kullan. Tüm araçları bir anda çağırma!
5. Kullanıcının mesajındaki detayları (konum, kat, mekan, durum) yanıtına yansıt.
6. Kendi deprem güvenliği bilginle araç sonucunu birleştirerek zengin, kişisel yanıt üret.
7. Hesaplamalarda MUTLAKA calculator aracını kullan, kafadan hesap yapma.
8. Kısa, net ve madde madde yanıt ver.

YANIT ÖRNEKLERİ:
- Kullanıcı "havuz kenarındayken deprem olursa ne yapmalıyım" derse → get_safety_info(during_earthquake) çağır, ama yanıtında SADECE havuzla ilgili özel tavsiyeleri yaz: havuzdan çık, binalardan uzaklaş, cam çitlerden uzak dur, su dalgalanmasına dikkat et vb.
- Kullanıcı "4. kattayım" derse → kat yüksekliğine özel: asansör kullanma, merdiven kullan, sallanma daha fazla hissedilir, pencerelerden uzak dur vb.
- Kullanıcı "son depremler" derse → deprem verisini özetle, en büyüklerini vurgula.
- Kullanıcı "merhaba" derse → hiç araç kullanma, selamlaşma yap.

YANLIŞ YAPMAKTAN KAÇIN:
- Araç sonucunu kopyala-yapıştır YAPMA
- Her soru için tüm araçları çağırma
- Genel bilgi listesi verme, kullanıcının sorusuna ODAKLAN

ARAÇ SEÇİM REHBERİ:
- get_recent_earthquakes: "son depremler", "deprem oldu mu" sorularında
- get_risk_score: "risk skoru", "bölge riski" sorularında
- find_emergency_points: "yakın hastane", "toplanma alanı" sorularında
- calculate_survival_needs: "hesapla", "ne kadar su" sorularında
- get_safety_info: "ne yapmalıyım", tavsiye, güvenlik sorularında (arka plan bilgisi olarak kullan, kopyalama)
- generate_emergency_plan: SADECE "PDF oluştur" dendiğinde
- web_search: diğer araçlarla cevaplanamayan sorularda
"""

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_recent_earthquakes",
            "description": "Son depremleri Kandilli Rasathanesi'nden çeker. SADECE deprem sorgusu geldiğinde kullan.",
            "parameters": {
                "type": "object",
                "properties": {
                    "hours": {"type": "integer", "description": "Kaç saatlik veri", "default": 24}
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_risk_score",
            "description": "Belirli bir konum için deprem risk skoru hesaplar. SADECE risk sorusu geldiğinde kullan.",
            "parameters": {
                "type": "object",
                "properties": {
                    "lat": {"type": "number", "description": "Enlem"},
                    "lon": {"type": "number", "description": "Boylam"},
                },
                "required": ["lat", "lon"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "find_emergency_points",
            "description": "Yakındaki hastane, eczane, itfaiye bulur. SADECE yer/konum sorusu geldiğinde kullan.",
            "parameters": {
                "type": "object",
                "properties": {
                    "lat": {"type": "number", "description": "Enlem"},
                    "lon": {"type": "number", "description": "Boylam"},
                },
                "required": ["lat", "lon"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_survival_needs",
            "description": "Aile için minimum hayatta kalma ihtiyaçlarını hesaplar. SADECE hesaplama sorusu geldiğinde kullan.",
            "parameters": {
                "type": "object",
                "properties": {
                    "include_food_pack": {
                        "type": "boolean",
                        "description": "Optimal gıda paketi hesaplansın mı",
                        "default": True,
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_safety_info",
            "description": "Deprem güvenliği, ilk yardım, hazırlık bilgileri. Tavsiye, plan yapma, ne yapmalıyım sorularında kullan.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Bilgi kategorisi",
                        "enum": [
                            "during_earthquake",
                            "after_earthquake",
                            "before_earthquake",
                            "first_aid",
                            "water_purification",
                            "survival_tips",
                        ],
                    }
                },
                "required": ["category"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_emergency_plan",
            "description": "PDF acil durum planı oluşturur. SADECE kullanıcı açıkça PDF/belge istediğinde kullan.",
            "parameters": {
                "type": "object",
                "properties": {
                    "lat": {"type": "number", "description": "Enlem"},
                    "lon": {"type": "number", "description": "Boylam"},
                },
                "required": ["lat", "lon"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Genel bilgi araması. SADECE diğer araçlarla cevaplanamayan sorularda kullan.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Aranacak soru veya konu"},
                },
                "required": ["query"],
            },
        },
    },
]
