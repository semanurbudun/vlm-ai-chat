# Semanur Büdün - 28.09.2026

class KeywordEngine:

    NOISE_KEYWORDS = {
        "tahta", "masa", "tabla", "tepsi", "tabak", "kase", "bardak",
        "çatal", "bıçak", "kaşık", "peçete", "örtü", "duvar", "zemin",
        "tezgah", "raf", "dolap", "arka plan", "arkaplan", "fon",
        "el", "eller", "kişi", "insan", "parmak",
        "table", "board", "tray", "plate", "bowl", "cup", "fork",
        "knife", "spoon", "napkin", "cloth", "wall", "floor",
        "counter", "shelf", "background", "hand", "hands", "person",
        "people", "finger"
    }

    def __init__(self):

        self.category_keywords = {


            "pizza": [
                "İtalyan mutfağı", "hamurlu yemekler", "fast food",
                "yemek", "restoran"
            ],
            "sandwich": [
                "ekmek", "aperatif", "atıştırmalık", "fast food",
                "pratik yemek"
            ],
            "hot dog": [
                "sosisli", "sokak yemeği", "fast food", "atıştırmalık",
                "amerikan mutfağı"
            ],
            "hamburger": [
                "fast food", "köfte", "ekmek arası", "amerikan mutfağı",
                "restoran"
            ],
            "cake": [
                "tatlı", "pasta", "fırın ürünü", "kutlama", "dessert"
            ],
            "donut": [
                "tatlı", "fırın ürünü", "atıştırmalık", "kahvaltı",
                "amerikan tatlısı"
            ],
            "banana": [
                "meyve", "tropikal meyve", "sağlıklı besin", "potasyum",
                "atıştırmalık"
            ],
            "apple": [
                "meyve", "sağlıklı besin", "vitamin", "doğal ürün",
                "atıştırmalık"
            ],
            "orange": [
                "meyve", "narenciye", "vitamin C", "sağlıklı besin",
                "turunçgil"
            ],
            "broccoli": [
                "sebze", "sağlıklı besin", "yeşil sebze", "vitamin",
                "diyet"
            ],
            "carrot": [
                "sebze", "köksel sebze", "sağlıklı besin", "vitamin",
                "yemek malzemesi"
            ],
            "coffee": [
                "içecek", "sıcak içecek", "kafein", "kahvaltı",
                "kahve kültürü"
            ],
            "wine glass": [
                "içecek", "şarap", "kadeh", "sofra", "alkollü içecek"
            ],
            "bottle": [
                "şişe", "içecek kabı", "su şişesi", "ambalaj", "günlük kullanım"
            ],
            "cup": [
                "bardak", "içecek kabı", "porselen", "sofra", "günlük kullanım"
            ],

            "backpack": [
                "çanta", "seyahat", "okul", "günlük kullanım", "ergonomi"
            ],
            "handbag": [
                "moda", "aksesuar", "kadın çantası", "giyim",
                "günlük kullanım"
            ],
            "suitcase": [
                "valiz", "seyahat", "bagaj", "tatil", "tekerlekli çanta"
            ],
            "bag": [
                "çanta", "aksesuar", "taşıma", "günlük kullanım", "moda"
            ],
            "umbrella": [
                "şemsiye", "yağmur", "aksesuar", "korunma", "günlük kullanım"
            ],
            "tie": [
                "kravat", "erkek giyim", "resmi kıyafet", "aksesuar",
                "iş kıyafeti"
            ],
            "hat": [
                "şapka", "aksesuar", "moda", "güneş koruması", "başlık"
            ],
            "glasses": [
                "gözlük", "aksesuar", "görme", "moda", "güneş gözlüğü"
            ],
            "watch": [
                "saat", "aksesuar", "zaman", "moda", "kol saati"
            ],
            "necklace": [
                "kolye", "takı", "aksesuar", "moda", "mücevher"
            ],
            "ring": [
                "yüzük", "takı", "aksesuar", "mücevher", "moda"
            ],


            "shoe": [
                "ayakkabı", "moda", "spor", "giyim", "aksesuar"
            ],
            "boot": [
                "bot", "ayakkabı", "kışlık", "deri", "moda"
            ],
            "sandal": [
                "sandalet", "yazlık ayakkabı", "moda", "rahat", "giyim"
            ],
            "shirt": [
                "gömlek", "giyim", "üst giyim", "moda", "kumaş"
            ],
            "t-shirt": [
                "tişört", "giyim", "günlük kıyafet", "pamuklu", "moda"
            ],
            "jacket": [
                "ceket", "dış giyim", "moda", "kışlık", "giyim"
            ],
            "dress": [
                "elbise", "kadın giyim", "moda", "kıyafet", "şık"
            ],
            "jeans": [
                "kot pantolon", "giyim", "denim", "günlük kıyafet", "moda"
            ],


            "cell phone": [
                "akıllı telefon", "mobil teknoloji", "elektronik",
                "iletişim", "teknoloji"
            ],
            "laptop": [
                "bilgisayar", "dizüstü", "teknoloji", "elektronik",
                "iş"
            ],
            "keyboard": [
                "klavye", "bilgisayar aksesuarı", "yazma", "teknoloji",
                "elektronik"
            ],
            "mouse": [
                "fare", "bilgisayar aksesuarı", "teknoloji", "elektronik",
                "ofis"
            ],
            "tv": [
                "televizyon", "ekran", "elektronik", "eğlence", "ev aleti"
            ],
            "remote": [
                "kumanda", "elektronik", "tv aksesuarı", "ev aleti", "teknoloji"
            ],
            "camera": [
                "fotoğraf makinesi", "fotoğrafçılık", "elektronik",
                "optik", "görüntüleme"
            ],
            "headphones": [
                "kulaklık", "ses", "müzik", "elektronik", "aksesuar"
            ],
            "book": [
                "kitap", "okuma", "yayın", "eğitim", "edebiyat"
            ],


            "chair": [
                "sandalye", "mobilya", "oturma", "ev", "iç mekan"
            ],
            "couch": [
                "kanepe", "mobilya", "oturma grubu", "ev", "iç mekan"
            ],
            "bed": [
                "yatak", "mobilya", "uyku", "yatak odası", "ev"
            ],
            "dining table": [
                "masa", "mobilya", "yemek", "ev", "iç mekan"
            ],
            "lamp": [
                "lamba", "aydınlatma", "ev", "dekorasyon", "iç mekan"
            ],
            "vase": [
                "vazo", "dekorasyon", "ev", "süs eşyası", "iç mekan"
            ],
            "clock": [
                "saat", "duvar saati", "dekorasyon", "zaman", "ev"
            ],
            "mirror": [
                "ayna", "dekorasyon", "ev", "iç mekan", "süs"
            ],


            "bottle": [
                "şişe", "mutfak", "içecek kabı", "cam", "günlük kullanım"
            ],
            "bowl": [
                "kase", "mutfak", "sofra", "yemek kabı", "porselen"
            ],
            "knife": [
                "bıçak", "mutfak", "kesici alet", "sofra", "çelik"
            ],
            "fork": [
                "çatal", "mutfak", "sofra", "yemek takımı", "çelik"
            ],
            "spoon": [
                "kaşık", "mutfak", "sofra", "yemek takımı", "çelik"
            ],
            "microwave": [
                "mikrodalga", "mutfak aleti", "ev aleti", "pişirme", "elektronik"
            ],
            "oven": [
                "fırın", "mutfak aleti", "pişirme", "ev aleti", "elektronik"
            ],
            "refrigerator": [
                "buzdolabı", "mutfak aleti", "soğutma", "ev aleti", "elektronik"
            ],


            "sports ball": [
                "top", "spor", "oyun", "antrenman", "fiziksel aktivite"
            ],
            "bicycle": [
                "bisiklet", "spor", "ulaşım", "iki tekerlekli", "hobi"
            ],
            "motorcycle": [
                "motosiklet", "ulaşım", "araç", "iki tekerlekli", "hobi"
            ],
            "skateboard": [
                "kaykay", "spor", "hobi", "sokak", "gençlik"
            ],
            "surfboard": [
                "sörf tahtası", "deniz", "spor", "hobi", "su sporu"
            ],
            "tennis racket": [
                "tenis raketi", "spor", "tenis", "hobi", "aktivite"
            ],
            "guitar": [
                "gitar", "müzik aleti", "hobi", "müzik", "sanat"
            ],
            "piano": [
                "piyano", "müzik aleti", "hobi", "müzik", "sanat"
            ],
            "violin": [
                "keman", "müzik aleti", "hobi", "müzik", "klasik müzik"
            ],


            "car": [
                "araba", "otomobil", "ulaşım", "araç", "motorlu taşıt"
            ],
            "truck": [
                "kamyon", "ticari araç", "ulaşım", "yük taşıma", "araç"
            ],
            "bus": [
                "otobüs", "toplu taşıma", "ulaşım", "araç", "yolcu taşıma"
            ],
            "train": [
                "tren", "demiryolu", "toplu taşıma", "ulaşım", "araç"
            ],
            "airplane": [
                "uçak", "havayolu", "ulaşım", "seyahat", "araç"
            ],
            "boat": [
                "tekne", "deniz", "ulaşım", "su aracı", "seyahat"
            ],


            "cat": [
                "kedi", "evcil hayvan", "hayvan", "memeli", "patili dost"
            ],
            "dog": [
                "köpek", "evcil hayvan", "hayvan", "memeli", "patili dost"
            ],
            "bird": [
                "kuş", "hayvan", "uçan canlı", "evcil hayvan", "doğa"
            ],
            "horse": [
                "at", "hayvan", "memeli", "çiftlik", "binicilik"
            ],
            "fish": [
                "balık", "hayvan", "su canlısı", "deniz", "akvaryum"
            ],


            "tree": [
                "ağaç", "doğa", "bitki", "orman", "yeşil"
            ],
            "flower": [
                "çiçek", "doğa", "bitki", "bahçe", "süs bitkisi"
            ],
            "plant": [
                "bitki", "doğa", "yeşil", "ev bitkisi", "bahçe"
            ],
        }

    def generate(self, object_name, model_keywords=None):
        model_keywords = model_keywords or []

        keywords = []

        for keyword in model_keywords:
            keyword = keyword.strip()

            if not keyword:
                continue

            if self._is_noise(keyword):
                continue

            if keyword.lower() not in [
                item.lower() for item in keywords
            ]:
                keywords.append(keyword)

        object_keywords = self._lookup_categories(object_name)

        for keyword in object_keywords:
            if keyword.lower() not in [
                item.lower() for item in keywords
            ]:
                keywords.append(keyword)

        return keywords[:8]

    def _lookup_categories(self, object_name):
        """
        object_name için uygun kategori keyword'lerini bulur.
        Önce tam eşleşme, sonra "anahtar kelime object_name içinde
        geçiyor mu" kontrolü yapılır.
        """

        object_name_lower = (object_name or "").lower().strip()

        if not object_name_lower:
            return []

        if object_name_lower in self.category_keywords:
            return self.category_keywords[object_name_lower]


        matched = []

        for key, values in self.category_keywords.items():

            tokens = (
                object_name_lower
                .replace("-", " ")
                .replace("_", " ")
                .split()
            )

            if key in tokens:
                matched.extend(values)

        if matched:
            return matched

        return []

    def _is_noise(self, keyword):
        """
        Bir keyword'ün, ana nesneyle değil sahnedeki ortam/arka plan
        öğeleriyle ilgili gürültülü bir kelime olup olmadığını
        kontrol eder.
        """

        words = keyword.lower().split()

        if not words:
            return True

        return all(word in self.NOISE_KEYWORDS for word in words)