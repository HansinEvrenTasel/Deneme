# AfetHazır AI — Yapay Zeka Destekli Deprem Hazırlık Asistanı

AfetHazır AI, Türkiye'deki ailelere kişiselleştirilmiş deprem ve afet hazırlık danışmanlığı sunan, yapay zeka destekli bir web uygulamasıdır. Kullanıcılar aile bilgilerini girer, sistem aileye özel hayatta kalma hesaplamaları yapar, deprem çantası takibi sağlar, gerçek zamanlı deprem verisi gösterir ve interaktif tatbikatlarla hazırlık düzeyini ölçer.

---

## Özellikler

### AI Ajan Sistemi
- **ReAct (Reasoning + Acting) döngüsü** ile çalışan akıllı ajan mimarisi
- Groq API üzerinden **Llama 3.3 70B** modeli ile doğal dil işleme
- **Function calling** ile 7 farklı aracı otomatik çağırma
- Şeffaf düşünce süreci paneli (ajan ne düşünüyor, hangi aracı çağırıyor)
- SSE (Server-Sent Events) ile gerçek zamanlı akış

### Araçlar (Tools)
| Araç | Açıklama |
|------|----------|
| `get_recent_earthquakes` | Kandilli Rasathanesi'nden son deprem verilerini çeker |
| `find_emergency_points` | OpenStreetMap Overpass API ile yakın hastane, eczane, itfaiye bulur |
| `calculate_survival_needs` | Aileye özel 7 günlük su, gıda, tıbbi malzeme hesaplar |
| `generate_emergency_plan` | Kişiselleştirilmiş PDF acil durum planı oluşturur |
| `get_safety_info` | Deprem öncesi/sırası/sonrası bilgi tabanından bilgi sunar |
| `get_risk_score` | Konuma göre bölgesel deprem risk skoru hesaplar |
| `web_search` | Genel sorular için LLM destekli web araması yapar |

### Bellek Sistemi (SQLite)
- **Aile Profil Belleği**: Üye bilgileri, sağlık durumları, özel ihtiyaçlar
- **Çanta Durum Belleği**: Deprem çantası öğeleri, doluluk oranı, son kullanma tarihleri
- **Etkileşim Belleği**: Geçmiş konuşma özetleri (bağlam sürekliliği)

### Frontend
- Karanlık tema "Acil Durum Komuta Merkezi" tasarımı
- GPU-hızlandırmalı CSS animasyonları
- Glassmorphism efektleri
- Responsive tasarım (masaüstü + mobil)
- 15 farklı interaktif deprem tatbikat senaryosu

---

## Teknoloji Yığını

| Katman | Teknolojiler |
|--------|-------------|
| **Backend** | Python 3.11+, FastAPI, Groq API (Llama 3.3 70B), SQLite, SSE |
| **Frontend** | React 19, Vite, Tailwind CSS v4, React Router v7, Leaflet, Recharts, Lucide React |
| **AI Mimari** | ReAct ajan döngüsü, function calling, çok araçlı orkestrasyon, intent sınıflandırma |
| **Veri Kaynakları** | Kandilli Rasathanesi, OpenStreetMap Overpass API |

---

## Kurulum

### Gereksinimler
- Python 3.11+
- Node.js 18+
- Groq API Key (ücretsiz: https://console.groq.com)

### 1. Projeyi Klonla
```bash
git clone <repo-url>
cd afethazir-ai
```

### 2. `.env` Dosyasını Yapılandır

Proje kök dizinindeki `.env` dosyasına Groq API anahtarını yaz:

```
GROQ_API_KEY=gsk_senin_api_anahtarin
GROQ_MODEL=llama-3.3-70b-versatile
```

### 3. Backend'i Başlat

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 4. Frontend'i Başlat

```bash
cd frontend
npm install
npm run dev
```

### 5. Tarayıcıda Aç

```
http://localhost:5173
```

---

## Kullanım Kılavuzu

### İlk Kurulum
1. **Ayarlar > Konum** sekmesinden haritada konumunu seç ve kaydet
2. **Ayarlar > Aile Üyeleri** sekmesinden aile bireylerini ekle (isim, yaş, kategori, sağlık durumu)
3. **Ayarlar > Acil Kişiler** sekmesinden acil durumda aranacak kişileri ekle
4. **Ayarlar > Deprem Çantası** sekmesinden "Otomatik Minimum Listeyi Doldur" butonuna tıkla

### Sohbet (AI Asistan)
- Sohbet sayfasında üst kısımdaki hızlı eylem butonlarını kullan veya doğrudan yaz
- Örnek komutlar:
  - "Son depremler neler?"
  - "Ailem için deprem hazırlık planı oluştur"
  - "Yakın hastaneleri göster"
  - "Çanta kontrol et"
  - "Tatbikat başlat"
- Sağ panelde ajanın düşünce sürecini gerçek zamanlı takip edebilirsin

### Dashboard
- Aile özeti, çanta doluluk oranı, son depremler, bölgesel risk skoru ve genel hazırlık durumunu tek bakışta gör

---

## Mimari

```
Kullanıcı → React UI → FastAPI API → Ajan Orkestratör → Araçlar
                                           │
                             ┌─────────────┼─────────────┐
                             │             │             │
                        Deprem API    Hesaplama      Harita
                        (Kandilli)   (7 gün min)   (Overpass)
                             │             │             │
                        Bilgi Tabanı   Belge Gen.   Web Arama
                        (JSON KB)    (FPDF2 PDF)   (Groq LLM)
                                           │
                                     SQLite Bellek
                               (Profil / Çanta / Etkileşim)
```

---

## Proje Yapısı

```
afethazir-ai/
├── backend/
│   ├── main.py                  # FastAPI uygulama, tüm API endpointleri
│   ├── config.py                # Ortam değişkenleri (.env okuma)
│   ├── requirements.txt         # Python bağımlılıkları
│   ├── agent/
│   │   ├── orchestrator.py      # ReAct ajan döngüsü (run + run_stream)
│   │   ├── prompts.py           # Sistem promptu ve araç tanımları (JSON)
│   │   └── intent_classifier.py # Kullanıcı niyeti sınıflandırma
│   ├── tools/
│   │   ├── earthquake_api.py    # Kandilli Rasathanesi veri çekme + risk skoru
│   │   ├── map_tool.py          # Overpass API ile acil nokta bulma (cache + retry)
│   │   ├── calculator.py        # 7 günlük hayatta kalma hesaplama motoru
│   │   ├── document_gen.py      # PDF acil durum planı üretici (FPDF2)
│   │   ├── knowledge_base.py    # Statik deprem bilgi tabanı
│   │   └── web_search.py        # LLM destekli genel arama
│   ├── memory/
│   │   ├── database.py          # SQLite tablo oluşturma (5 tablo)
│   │   ├── profile_memory.py    # Aile üyeleri + acil kişiler CRUD
│   │   ├── state_memory.py      # Deprem çantası öğeleri CRUD
│   │   └── interaction_memory.py # Konuşma geçmişi ve bağlam özeti
│   └── models/
│       └── schemas.py           # Pydantic veri modelleri
├── frontend/
│   ├── index.html               # Google Fonts, favicon
│   ├── src/
│   │   ├── main.jsx             # React giriş noktası (StrictMode, ToastProvider)
│   │   ├── App.jsx              # Router yapılandırması
│   │   ├── index.css            # Tasarım sistemi (CSS değişkenleri, animasyonlar)
│   │   ├── pages/
│   │   │   ├── ChatPage.jsx     # Sohbet + düşünce paneli sayfası
│   │   │   ├── Dashboard.jsx    # Kontrol paneli (6 kart)
│   │   │   └── Settings.jsx     # Ayarlar (4 sekme)
│   │   ├── components/
│   │   │   ├── ChatPanel.jsx    # Mesaj baloncukları, tatbikat, SSE bağlantısı
│   │   │   ├── ThinkingPanel.jsx # Ajan düşünce süreci timeline
│   │   │   ├── Sidebar.jsx      # Genişleyebilir yan menü + mobil alt bar
│   │   │   ├── QuickActions.jsx # Hızlı eylem butonları
│   │   │   ├── Toast.jsx        # Global bildirim sistemi
│   │   │   ├── dashboard/       # FamilySummary, BagStatus, RecentQuakes,
│   │   │   │                    # RiskGauge, ReadinessScore, QuickDashActions
│   │   │   └── settings/        # FamilyMembers, EmergencyContacts,
│   │   │                        # BagManager, LocationSettings, Toast
│   │   └── utils/
│   │       └── api.js           # Axios API istemcisi + SSE bağlantısı
│   └── package.json
├── data/
│   ├── knowledge_base.json      # Deprem bilgi tabanı (6 kategori)
│   └── drill_scenarios.json     # 15 tatbikat senaryosu
├── .env                         # API anahtarları (git'e eklenmez)
├── prompt.txt                   # Geliştirme sürecinde kullanılan promptlar
└── README.md
```

---

## API Endpointleri

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| GET | `/` | Sunucu durum kontrolü |
| POST | `/api/chat` | AI sohbet (JSON) |
| GET | `/api/chat/stream` | AI sohbet (SSE akış) |
| GET | `/api/family` | Aile bilgileri |
| POST | `/api/family/member` | Üye ekle |
| DELETE | `/api/family/member/:id` | Üye sil |
| POST | `/api/family/contact` | Acil kişi ekle |
| DELETE | `/api/family/contact/:id` | Acil kişi sil |
| GET | `/api/bag` | Çanta durumu |
| POST | `/api/bag/item` | Öğe ekle |
| PUT | `/api/bag/item/:id/available` | Öğe durumunu değiştir |
| DELETE | `/api/bag/item/:id` | Öğe sil |
| GET | `/api/earthquakes` | Son depremler |
| GET | `/api/risk` | Bölgesel risk skoru |
| GET | `/api/emergency-points` | Yakın acil noktalar |
| POST | `/api/generate-plan` | PDF plan oluştur |
| GET | `/api/calculate` | Hayatta kalma hesaplaması |
| GET | `/api/drill/random` | Rastgele tatbikat senaryosu |
| POST | `/api/drill/evaluate` | Tatbikat değerlendirme |
