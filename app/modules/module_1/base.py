from abc import ABC, abstractmethod
from .exceptions import GecersizVeriHatasi, YetersizStokHatasi


# Tüm depo ürün türleri için ortak özellikleri ve kuralları tanımlayan soyut taban sınıf
class Depo(ABC):

    # Metin alanlarının boş olmamasını ve temizlenmesini sağlayan yardımcı metot
    @staticmethod
    def _metin_dogrula(deger, alan_adi):
        if isinstance(deger, bool) or not isinstance(deger, str) or not deger.strip():
            raise GecersizVeriHatasi(f"{alan_adi} geçerli bir metin olmalı ve boş bırakılamaz.")
        return deger.strip()

    # Sayısal değerlerin geçerliliğini ve alt sınırını kontrol eden yardımcı metot
    @staticmethod
    def _sayi_dogrula(deger, alan_adi):
        if isinstance(deger, bool) or not isinstance(deger, int) or deger < 0:
            raise GecersizVeriHatasi(f"{alan_adi} deger 0 veya pozitif bir doğal sayı olmalı.")
        return deger

    # Depo ürün nesnesinin temel niteliklerini doğrulayarak başlatır
    def __init__(self, ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu):
        self._ad = self._metin_dogrula(ad, "ad")
        self._urun_id = self._metin_dogrula(urun_id, "urun_id")
        self._sku = self._metin_dogrula(sku, "sku")
        self._raf = self._metin_dogrula(raf, "raf")
        self._bolum = self._metin_dogrula(bolum, "bolum")
        self._kategori = self._metin_dogrula(kategori, "kategori")
        self._miktar = self._sayi_dogrula(miktar, "miktar")
        if stok_durumu not in ("in_stock", "low_stock", "out_of_stock"):
            raise GecersizVeriHatasi("stok_durumu gecersiz.")
        self._stok_durumu = stok_durumu

    # Mevcut stok miktarını döndürür
    @property
    def miktar(self):
        return self._miktar

    # Stok miktarını doğrulayarak günceller ve stok durumunu yeniler
    @miktar.setter
    def miktar(self, yeni):
        self._miktar = self._sayi_dogrula(yeni, "miktar")
        self.stok_durumu_guncelle()

    # Ürünün benzersiz kimlik numarasını döndürür
    @property
    def urun_id(self):
        return self._urun_id

    # Ürünün SKU stok kodunu döndürür
    @property
    def sku(self):
        return self._sku

    # Ürün adını döndürür
    @property
    def ad(self):
        return self._ad

    # Ürün kategorisini döndürür
    @property
    def kategori(self):
        return self._kategori

    # Ürünün güncel stok durumunu döndürür
    @property
    def stok_durumu(self):
        return self._stok_durumu

    # Ürünün bulunduğu raf bilgisini döndürür
    @property
    def raf(self):
        return self._raf

    # Ürünün raf bilgisini doğrulayarak günceller
    @raf.setter
    def raf(self, yeni):
        self._raf = self._metin_dogrula(yeni, "raf")

    # Ürünün bulunduğu depo bölümünü döndürür
    @property
    def bolum(self):
        return self._bolum

    # Ürünün depo bölümünü doğrulayarak günceller
    @bolum.setter
    def bolum(self, yeni):
        self._bolum = self._metin_dogrula(yeni, "bolum")

    # Alt sınıflara özgü kritik stok eşiğini hesaplayan soyut metot
    @abstractmethod
    def kritik_esik_hesapla(self):
        pass

    # Alt sınıflara özgü depolama özet bilgisini döndüren soyut metot
    @abstractmethod
    def depolama_ozeti(self):
        pass

    # Belirtilen talep adedi için ürünün sevkiyata uygun olup olmadığını kontrol eder
    @abstractmethod
    def sevkiyat_uygun_mu(self, talep_adedi):
        pass

    # Mevcut miktara göre stok durumunu otomatik günceller
    def stok_durumu_guncelle(self):
        if self._miktar == 0:
            self._stok_durumu = "out_of_stock"
        elif self._miktar <= self.kritik_esik_hesapla():
            self._stok_durumu = "low_stock"
        else:
            self._stok_durumu = "in_stock"

    # Depodaki mevcut ürün stoğuna belirtilen miktarda ekleme yapar
    def stok_ekle(self, adet):
        self._sayi_dogrula(adet, "adet")
        if adet == 0:
            raise GecersizVeriHatasi("Adet değişmedi")
        self.miktar = self._miktar + adet

    # Depodaki mevcut ürün stoğundan belirtilen miktarda düşüm yapar
    def stok_cikar(self, adet):
        self._sayi_dogrula(adet, "adet")
        if adet == 0:
            raise GecersizVeriHatasi("Adet değişmedi")
        elif adet > self._miktar:
            raise YetersizStokHatasi("Çıkarmak istediğiniz adet stoktan fazla olamaz")
        self.miktar = self._miktar - adet

    # Sözlük verisinden yeni bir depo ürün nesnesi oluşturur
    @classmethod
    def sozlukten_olustur(cls, veri):
        if not isinstance(veri, dict):
            raise GecersizVeriHatasi("Veri bir sözlük (dict) olmalıdır.")
        return cls(
            ad=veri.get("ad"),
            urun_id=veri.get("urun_id"),
            sku=veri.get("sku"),
            raf=veri.get("raf"),
            bolum=veri.get("bolum"),
            kategori=veri.get("kategori"),
            miktar=veri.get("miktar", 0),
            stok_durumu=veri.get("stok_durumu", "in_stock"),
        )

    # Ürün bilgilerini okunabilir metin formatında döndürür
    def __str__(self):
        return f"[{self.sku}] {self.ad} - Miktar: {self.miktar} ({self.stok_durumu}) | Konum: {self.bolum}/{self.raf}"

    # İki ürün nesnesinin ürün kimliği üzerinden eşitliğini kontrol eder
    def __eq__(self, diger):
        if not isinstance(diger, Depo):
            return False
        return self.urun_id == diger.urun_id