# VLM AI Chat · Görsel Analiz ve Web Araştırma Asistanı

YOLO11 nesne tespiti ile yerel çalışan görsel dil modellerini (VLM) birleştirerek görsellerdeki ana nesneyi belirleyen, anahtar kelimeler üreten, web'de araştırma yapan ve bulunan sayfaları özetleyen, komut satırında çalışan bir yapay zekâ uygulaması. Tüm modeller **Ollama** üzerinden yerelde çalışır; görseller bir bulut servisine gönderilmez.

> Demo videosu: `VLM-Demo-Video.mp4` · Teknik rapor: `1_VLM_Teknik_Rapor.pdf`

---

## Özellikler

- **İki aşamalı görsel analiz:** Önce **YOLO11n** görseldeki nesneleri tespit eder, ardından **Qwen2.5-VL (3B)** görseli inceleyerek ana nesneyi ve görsel tanımını netleştirir.
- **Akıllı anahtar kelime üretimi:** Anahtar kelimeler üretilir ve **Qwen3 (8B)** ile nesneye ve görsel tanıma uygunluk açısından doğrulanır.
- **Bağlam takibi:** Yeni görsel önceki nesneyle ilişkiliyse önceki tur bağlama eklenir; ilgisizse bağlam sıfırlanır.
- **Sorgu havuzu:** Nesne ve anahtar kelime kombinasyonlarından en fazla 8 farklı arama sorgusu oluşturulur.
- **Çok kaynaklı web araması:** Bing ve DuckDuckGo sonuçları birleştirilir, engelli alan adları elenir, sonuçlar alaka puanına göre sıralanır.
- **Sayfa okuma ve özetleme:** Bulunan sayfaların ana metni çıkarılır ve yerel LLM ile **özet + önemli bilgiler** halinde sunulur.
- **Sohbet geçmişi:** Her tur `sohbet_gecmisi.json` dosyasına kaydedilir.

## Nasıl Çalışır?

```
Görsel (URL / dosya yolu)
        │
        ▼
 ImageLoader ──► Görseli indirir / doğrular
        │
        ▼
 ImageAnalyzer (YOLO11n) ──► Nesne tespiti
        │
        ▼
 OllamaAnalyzer (Qwen2.5-VL + Qwen3) ──► Ana nesne + görsel tanım + ilk anahtar kelimeler
        │
        ▼
 KeywordEngine + KeywordValidator ──► Anahtar kelime üretimi ve doğrulama
        │
        ▼
 ContextValidator ──► Önceki turla ilişki kontrolü
        │
        ▼
 QueryBuilder ──► Arama sorgu havuzu
        │
        ▼
 WebSearch (Bing + DuckDuckGo) ──► Sonuç toplama, filtreleme, sıralama
        │
        ▼
 WebPageReader + WebContentAnalyzer ──► Sayfa metni + LLM özeti
        │
        ▼
 ConversationStorage ──► sohbet_gecmisi.json
```

Her tur için en az 3 ilgili sayfa bulunana kadar sorgu havuzu denenir; her sorgudan en fazla 2 sonuç alınır.

## Proje Yapısı

| Dosya | Açıklama |
|---|---|
| `main.py` | Giriş noktası; sohbet döngüsü ve tur akışı |
| `image_loader.py` | URL veya dosya yolundan görsel yükleme (`downloaded_images/`) |
| `image_analyzer.py` | YOLO11n ile nesne tespiti |
| `ollama_analyzer.py` | Qwen2.5-VL ve Qwen3 ile görsel analiz |
| `keyword_engine.py` | Anahtar kelime üretimi |
| `keyword_validator.py` | Anahtar kelimelerin LLM ile doğrulanması |
| `context_validator.py` | Önceki nesneyle bağlam ilişkisinin kontrolü |
| `query_builder.py` | Arama sorgu havuzunun oluşturulması |
| `web_search.py` | Bing / DuckDuckGo araması, filtreleme ve sıralama |
| `web_page_reader.py` | Web sayfalarından ana metnin çıkarılması |
| `web_content_analyzer.py` | Sayfa içeriğinin LLM ile özetlenmesi |
| `storage.py` | Sohbet geçmişinin JSON olarak saklanması |
| `yolo11n.pt` | YOLO11n model ağırlıkları |
| `araba.jpg`, `canta.jpg`, `yemek.jpg` | Deneme görselleri |

## Kurulum

**Gereksinimler:**

- Python 3.10+ (3.11 ile geliştirildi)
- [Ollama](https://ollama.com) (kurulu ve çalışır durumda)
- Modelleri çalıştırmak için yeterli RAM / VRAM (Qwen3 8B için en az ~8 GB önerilir)

### 1. Ollama modellerini indirin

```bash
ollama pull qwen2.5vl:3b
ollama pull qwen3:8b
```

Ollama'nın `http://localhost:11434` adresinde çalıştığından emin olun.

### 2. Projeyi kurun

```bash
git clone https://github.com/<kullanici-adi>/vlm-ai-chat.git
cd vlm-ai-chat

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

> `yolo11n.pt` projeyle birlikte gelir. Eksikse `ultralytics` ilk çalıştırmada otomatik olarak indirir.

## Kullanım

```bash
python main.py
```

Bir görsel URL'si ya da dosya yolu girin. Çıkmak için `q`, `çıkış` veya `exit` yazın.

Örnek çıktı (değerler temsilidir):

```
============================================================
                ARAŞTIRMA SONUCU
============================================================

Obje:
  araba

Anahtar kelimeler:
  • ...

Web araştırma sonuçları:

------------------------------------------------------------
[1] Sayfa başlığı
     https://...

  Özet:
    ...

  Önemli bilgiler:
    - ...
============================================================
```

## Yapılandırma

Varsayılan modeller ve Ollama adresi ilgili sınıfların içinde tanımlıdır:

| Ayar | Dosya | Varsayılan |
|---|---|---|
| Görsel model | `ollama_analyzer.py` | `qwen2.5vl:3b` |
| Metin modeli | `ollama_analyzer.py`, `keyword_validator.py`, `context_validator.py`, `web_content_analyzer.py` | `qwen3:8b` |
| Ollama API | aynı dosyalar | `http://localhost:11434/api/generate` |
| Tespit modeli | `image_analyzer.py` | `yolo11n.pt` |
| Arama ayarları | `main.py` | 8 sorgu, sorgu başına 5 sonuç, en az 3 nihai sonuç |

## Sınırlamalar

- Ollama çalışmıyorsa veya modeller indirilmemişse analiz yapılamaz.
- Arama motorlarının hız sınırları nedeniyle bazı turlarda sonuç dönmeyebilir.
- Yanıt süresi donanıma bağlıdır; CPU'da her tur birkaç dakika sürebilir.

## Geliştirici

**Semanur Büdün** · Fikirbuzz
