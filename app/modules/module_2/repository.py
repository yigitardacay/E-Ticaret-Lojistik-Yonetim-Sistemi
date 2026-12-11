import json
import os
# Siparişleri bellekte sözlük olarak tutan veri deposu
class SiparisVeriDeposu:
    # Boş bir veri deposu oluşturur
    def __init__(self):
        self._siparisler = {}
    # Sipariş ekler, aynı ID varsa hata verir
    def ekle(self, siparis):
        if siparis.siparis_no in self._siparisler:
            raise ValueError(f"Bu ID zaten kayıtlı: {siparis.siparis_no}")
        self._siparisler[siparis.siparis_no] = siparis
    # Siparişi siler ve silinen siparişi döndürür
    def sil(self, siparis_no):
        if siparis_no not in self._siparisler:
            raise KeyError(f"Sipariş bulunamadı: {siparis_no}")
        return self._siparisler.pop(siparis_no)
    # Mevcut siparişin kaydını günceller
    def guncelle(self, siparis):
        if siparis.siparis_no not in self._siparisler:
            raise KeyError(f"Sipariş bulunamadı: {siparis.siparis_no}")
        self._siparisler[siparis.siparis_no] = siparis
    # ID ile sipariş bulur, yoksa None döner
    def no_ile_bul(self, siparis_no):
        return self._siparisler.get(siparis_no)
    # Tüm siparişleri liste olarak verir
    def tumunu_getir(self):
     return list(self._siparisler.values())
    # Müşteri adına göre büyük küçük harf duyarsız filtreler
    def musteriye_gore_bul(self, musteri_adi):
        aranan = self.isim_normallestir(musteri_adi)
        return [siparis for siparis in self._siparisler.values() if self.isim_normallestir(siparis.musteri_adi) == aranan]
    # Duruma göre filtreler
    def duruma_gore_bul(self, durum):
        return [siparis for siparis in self._siparisler.values() if siparis.durum == durum]
    # Sipariş türüne göre filtreler
    def ture_gore_bul(self, siparis_turu):
        return [siparis for siparis in self._siparisler.values() if siparis.siparis_turu_getir() == siparis_turu]
    # ID kayıtlı mı söyler
    def var_mi(self, siparis_no):
      return siparis_no in self._siparisler
    # Kayıtlı sipariş sayısını verir
    def say(self):
        return len(self._siparisler)
    # Tüm kayıtları temizler
    def temizle(self):
        self._siparisler = {}
    # İsimleri karşılaştırmak için boşlukları ve harf boyutunu eşitler
    @staticmethod
    def isim_normallestir(ad):
        metin = " ".join(str(ad).split())
        for harf in ("İ", "I", "ı"):
            metin = metin.replace(harf, "i")
        return metin.lower()
    # Hazır sipariş listesinden veri deposu kurar
    @classmethod
    def siparislerden_olustur(cls, siparisler):
        veri_deposu = cls()
        for siparis in siparisler:
            veri_deposu.ekle(siparis)
        return veri_deposu
# Siparişleri json dosyasında kalıcı tutan veri deposu
class JsonSiparisVeriDeposu(SiparisVeriDeposu):
    # Dosya yolunu ve sipariş üretici fonksiyonu dışarıdan alır
    def __init__(self, dosya_yolu, siparis_uretici):
        super().__init__()
        if not callable(siparis_uretici):
            raise TypeError("siparis_uretici çağrılabilir olmalıdır.")
        self._dosya_yolu = dosya_yolu
        self._siparis_uretici = siparis_uretici
        self.yukle()
    # Dosya yolunu döndürür
    @property
    def dosya_yolu(self):
        return self._dosya_yolu
    # Dosyadaki kayıtları belleğe yükler
    def yukle(self):
        self._siparisler = {}
        if not os.path.exists(self._dosya_yolu):
            return
        with open(self._dosya_yolu, "r", encoding="utf-8") as dosya:
            try:
                satirlar = json.load(dosya)
            except json.JSONDecodeError as hata:
                raise ValueError(f"JSON dosyası bozuk: {hata}") from hata
        if not isinstance(satirlar, list):
            raise ValueError("JSON dosyasının kökü liste olmalıdır.")
        for satir in satirlar:
            siparis = self._siparis_uretici(satir)
            self._siparisler[siparis.siparis_no] = siparis
    # Bellekteki kayıtları dosyaya yazar
    def kaydet(self):
        satirlar = [siparis.sozluge_cevir() for siparis in self._siparisler.values()]
        gecici_yol = self._dosya_yolu + ".tmp"
        with open(gecici_yol, "w", encoding="utf-8") as dosya:
            json.dump(satirlar, dosya, ensure_ascii=False, indent=2)
        os.replace(gecici_yol, self._dosya_yolu)
    # Sipariş ekler ve dosyayı günceller
    def ekle(self, siparis):
        super().ekle(siparis)
        try:
            self.kaydet()
        except Exception:
            self._siparisler.pop(siparis.siparis_no)
            raise
    # Sipariş siler ve dosyayı günceller
    def sil(self, siparis_no):
        silinen = super().sil(siparis_no)
        try:
            self.kaydet()
        except Exception:
            self._siparisler[siparis_no] = silinen
            raise
        return silinen
    # Sipariş günceller ve dosyayı günceller
    def guncelle(self, siparis):
        onceki = self._siparisler.get(siparis.siparis_no)
        super().guncelle(siparis)
        try:
            self.kaydet()
        except Exception:
            self._siparisler[siparis.siparis_no] = onceki
            raise
    # Tüm kayıtları siler ve dosyayı günceller
    def temizle(self):
         onceki = self._siparisler
        super().temizle()
        try:
            self.kaydet()
        except Exception:
            self._siparisler = onceki
            raise
