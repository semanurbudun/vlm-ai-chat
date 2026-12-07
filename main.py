# Semanur Büdün - 28.09.2026

from image_loader import ImageLoader, ImageLoadError
from image_analyzer import ImageAnalyzer
from ollama_analyzer import OllamaAnalyzer
from keyword_engine import KeywordEngine
from keyword_validator import KeywordValidator
from context_validator import ContextValidator
from query_builder import QueryBuilder
from web_search import WebSearch
from web_page_reader import WebPageReader
from web_content_analyzer import WebContentAnalyzer
from storage import ConversationStorage


EXIT_COMMANDS = {"q", "çıkış", "cikis", "exit", "quit"}

MIN_FINAL_RESULTS = 3
MAX_QUERY_POOL = 8
RESULTS_PER_QUERY = 5
MAX_RESULTS_PER_QUERY = 2


def _query_type_tag(query, object_name):
    """
    Bir sorgunun sadece ana obje adından mı, yoksa en az bir anahtar
    kelime içerip içermediğini belirtir. Sadece istatistiksel amaçla
    kullanılır; kullanıcıya gösterilmez.
    """

    if query.strip().lower() == object_name.strip().lower():
        return "sadece ana obje"

    return "anahtar kelime bazlı"


def _print_final_result(object_name, keywords, analyzed_pages):
    """
    Kullanıcıya gösterilecek NİHAİ araştırma sonucunu yazdırır.
    PDF'teki görev tanımına göre kullanıcıya sunulması gerekenler:
      1. Belirlenen obje ismi
      2. Anahtar kelimeler
      3. Web araştırma sonuçları (özet + önemli bilgiler)
    """

    print("\n" + "=" * 60)
    print("                ARAŞTIRMA SONUCU")
    print("=" * 60)

    print("\nObje:")
    print(f"  {object_name}")

    print("\nAnahtar kelimeler:")

    if not keywords:
        print("  (Anahtar kelime üretilemedi.)")
    else:
        for keyword in keywords:
            print(f"  • {keyword}")

    print("\nWeb araştırma sonuçları:")

    if not analyzed_pages:
        print("\n  İlgili web sayfası bulunamadı.")
        print("=" * 60)
        return

    for index, page in enumerate(analyzed_pages, start=1):

        print("\n" + "-" * 60)
        print(f"[{index}] {page['title']}")
        print(f"     {page['url']}")

        print("\n  Özet:")
        summary = page.get("summary", "") or "Özet oluşturulamadı."
        print(f"    {summary}")

        key_points = page.get("key_points", [])

        if key_points:
            print("\n  Önemli bilgiler:")
            for point in key_points:
                print(f"    - {point}")

    print("\n" + "=" * 60)


def run_single_turn(
    image_source,
    analyzer,
    ollama,
    keyword_engine,
    keyword_validator,
    context_validator,
    query_builder,
    web_search,
    page_reader,
    content_analyzer,
    storage,
    previous_object,
    previous_keywords
):
    """
    Tek bir görüntü için tüm pipeline'ı (analiz -> anahtar kelime ->
    arama -> okuma -> özetleme -> kayıt) çalıştırır ve bir sonraki
    tur için bağlam bilgisini (obje adı, anahtar kelimeler) döndürür.

    NOT: Bu fonksiyon artık ara işlem mesajları basmaz; yalnızca
    en sonda _print_final_result() ile nihai sonucu yazdırır.
    Teknik hata durumları sessizce ele alınır (kullanıcıya sadece
    özet bir hata mesajı gösterilir, main() içinde).
    """

    loader = ImageLoader()

    image_path = loader.resolve(image_source)

    detections = analyzer.analyze(image_path)

    if not detections:
        print("\nGörüntüde belirgin bir nesne tespit edilemedi.")
        return previous_object, previous_keywords


    analysis = ollama.analyze(detections, image_path)

    object_name = str(analysis.get("object", "")).strip()

    if not object_name:
        print("\nGörüntüdeki ana nesne belirlenemedi.")
        return previous_object, previous_keywords

    keywords = keyword_engine.generate(
        object_name,
        analysis.get("keywords", [])
    )

    if not keywords:
        print("\nBu obje için anahtar kelime üretilemedi.")
        return previous_object, previous_keywords

    validated_keywords, _removed_keywords = keyword_validator.filter(
        object_name,
        analysis.get("visual_description", ""),
        keywords
    )

    keywords = validated_keywords

    context_keywords = None

    if previous_object:
        if context_validator.is_relevant(previous_object, object_name):
            context_keywords = [previous_object] + list(previous_keywords or [])

    query_pool = query_builder.build(
        object_name,
        keywords,
        context_keywords,
        limit=MAX_QUERY_POOL
    )

    if not query_pool:
        print("\nBu obje için uygun arama sorgusu oluşturulamadı.")
        return previous_object, previous_keywords

    analyzed_pages = []
    visited_urls = set()
    used_queries = []

    for query in query_pool:

        if len(analyzed_pages) >= MIN_FINAL_RESULTS:
            break

        used_queries.append(query)

        tag = _query_type_tag(query, object_name)

        results = web_search.search(
            query,
            max_results=RESULTS_PER_QUERY
        )

        if not results:
            continue

        added_from_this_query = 0

        for result in results:

            url = str(result.get("url", "")).strip()

            if not url or url.lower() in visited_urls:
                continue

            visited_urls.add(url.lower())

            entry = {
                "query": query,
                "title": result.get("title", ""),
                "url": url,
                "description": result.get("description", "")
            }

            if added_from_this_query >= MAX_RESULTS_PER_QUERY:
                continue

            if len(analyzed_pages) >= MIN_FINAL_RESULTS + 2:
                continue

            try:
                page = page_reader.read(url)

                content = str(page.get("content", "")).strip()

                if not content:
                    continue

                content_analysis = content_analyzer.analyze(
                    object_name,
                    keywords,
                    page.get("title", entry["title"]),
                    content
                )

                if not content_analysis.get("relevant", True):
                    continue

                analyzed_pages.append({
                    "query": query,
                    "query_type": tag,
                    "title": page.get("title", entry["title"]),
                    "url": page.get("url", url),
                    "summary": content_analysis.get("summary", ""),
                    "key_points": content_analysis.get("key_points", [])
                })

                added_from_this_query += 1

            except Exception:
                continue

    storage.save_entry({
        "image_source": image_source,
        "resolved_image_path": image_path,
        "object": object_name,
        "visual_description": analysis.get("visual_description", ""),
        "keywords": keywords,
        "search_queries": used_queries,
        "results": analyzed_pages
    })

    _print_final_result(
        object_name,
        keywords,
        analyzed_pages
    )

    return object_name, keywords


def main():
    print("=" * 60)
    print("              AI IMAGE CHAT")
    print("=" * 60)
    print("\nHer turda bir görüntü adresi girin (web URL'i veya yerel")
    print("dosya yolu olabilir). Programdan çıkmak için 'çıkış' yazın.")

    analyzer = ImageAnalyzer()
    ollama = OllamaAnalyzer()
    keyword_engine = KeywordEngine()
    keyword_validator = KeywordValidator()
    context_validator = ContextValidator()
    query_builder = QueryBuilder()
    web_search = WebSearch()
    page_reader = WebPageReader()
    content_analyzer = WebContentAnalyzer()
    storage = ConversationStorage()

    previous_object = None
    previous_keywords = []

    while True:
        print("\n" + "-" * 60)

        try:
            image_source = input(
                "\nGörüntü dosyasının yolunu veya URL'ini girin "
                "('çıkış' ile çıkabilirsiniz): "
            ).strip()

        except (EOFError, KeyboardInterrupt):
            print("\n\nGörüşmek üzere!")
            break

        if image_source.lower() in EXIT_COMMANDS:
            print("\nGörüşmek üzere!")
            break

        if not image_source:
            print("\nLütfen bir dosya yolu, URL veya 'çıkış' girin.")
            continue

        try:
            previous_object, previous_keywords = run_single_turn(
                image_source,
                analyzer,
                ollama,
                keyword_engine,
                keyword_validator,
                context_validator,
                query_builder,
                web_search,
                page_reader,
                content_analyzer,
                storage,
                previous_object,
                previous_keywords
            )

        except ImageLoadError as error:
            # Kısa ve anlaşılır hata mesajı.
            print(f"\nGörüntü yüklenemedi: {error}")
            print("Lütfen geçerli bir dosya yolu veya URL girin.")

        except Exception:
            print("\nBu görüntü işlenemedi. Lütfen tekrar deneyin.")


if __name__ == "__main__":
    main()