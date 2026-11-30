from .base import Depo
# Standart depo ürünlerinin kritik eşik ve depolama kurallarını yöneten alt sınıf
class StandartUrun(Depo):
    # Standart ürünü kritik eşik değeriyle başlatır
    def __init__(self, ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu,kritik_esik=10):
        super().__init__(ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu)
        self._kritik_esik = self._sayi_dogrula(kritik_esik,"kritik_esik")
        self.stok_durumu_guncelle()

    # Ürünün kritik eşik değerini döndürür
    @property
    def kritik_esik(self):
        return self._kritik_esik
    
    # Ürünün kritik eşik değerini hesaplatır
    def kritik_esik_hesapla(self):
        return self.kritik_esik

    # Ürünün depolama özeti fonksiyonunda özetini döndürür
    def depolama_ozeti(self):
        return f"Standart Ürün: {self.ad} | Konum: {self.bolum}/{self.raf} | Kritik Eşik: {self.kritik_esik}"

# Sıcaklık ve son kullanma tarihi hassasiyeti olan soğuk zincir ürünlerini yöneten alt sınıf
class SogukZincirUrunu(Depo):
    # Soğuk zincir ürününü sıcaklık ve son kullanma tarihi doğrulamasıyla başlatır
    def __init__(self, ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu, hedef_sicaklik=4, son_kullanma_tarihi="2026-12-31"):
        super().__init__(ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu)
        if isinstance(hedef_sicaklik, bool) or not isinstance(hedef_sicaklik, (int, float)) or not (-25 <= hedef_sicaklik <= 15):
            raise ValueError("Hedef sıcaklık değeri -25 ile +15 derece arasında bir sayı olmalı.")
        self._hedef_sicaklik = hedef_sicaklik
        self._son_kullanma_tarihi = self._metin_dogrula(son_kullanma_tarihi, "son_kullanma_tarihi")
        self.stok_durumu_guncelle()

    # Ürünün hedef sıcaklık değerini döndürür
    @property
    def hedef_sicaklik(self):
        return self._hedef_sicaklik
    
    # Ürünün hedef sıcaklık değerini değiştirir ve yeni değeri kontrol eder
    @hedef_sicaklik.setter
    def hedef_sicaklik(self, yeni):
        if isinstance(yeni, bool) or not isinstance(yeni, (int, float)) or not (-25 <= yeni <= 15):
            raise ValueError("Hedef sıcaklık değeri -25 ile +15 derece arasında bir sayı olmalı.")
        self._hedef_sicaklik = yeni
        self.stok_durumu_guncelle()

    # Ürünün son kullanma tarihini döndürür
    @property
    def son_kullanma_tarihi(self):
        return self._son_kullanma_tarihi

    # Ürünün özel kritik eşik hesapla metodunu döndürür
    def kritik_esik_hesapla(self):
        return 25 if self._hedef_sicaklik < 0 else 15

    # Ürünün özel metodu (depolama özeti) değerini döndürür
    def depolama_ozeti(self):
        return f"Soğuk Zincir Ürünü: {self.ad} | Konum: {self.bolum}/{self.raf} | Sıcaklık: {self.hedef_sicaklik}°C | SKT: {self.son_kullanma_tarihi}"

# Kırılganlık seviyesine göre kritik eşik belirleyen hassas ürünleri yöneten alt sınıf
class HassasUrun(Depo):
    # Hassas ürünü kırılganlık seviyesi değeriyle başlatır
    def __init__(self, ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu,kirilganlik_seviyesi="orta"):
        super().__init__(ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu)
        seviye = self._metin_dogrula(kirilganlik_seviyesi, "kirilganlik_seviyesi").lower()
        if seviye not in ("dusuk", "orta", "yuksek"):
            raise ValueError("Değer (dusuk , orta veya yuksek) değerlerinden biri olmalı")
        self._kirilganlik_seviyesi=seviye
        self.stok_durumu_guncelle()

    # Kırılganlık seviyesi değerini döndürür
    @property
    def kirilganlik_seviyesi(self):
        return self._kirilganlik_seviyesi

    # Kırılganlık seviyesini değiştirmeye ve yeni değeri kontorl etmeye yarar
    @kirilganlik_seviyesi.setter
    def kirilganlik_seviyesi(self,seviye):
        seviye = self._metin_dogrula(seviye, "kirilganlik_seviyesi").lower()
        if seviye not in ("dusuk", "orta", "yuksek"):
            raise ValueError("Kırılganlık seviyesi dusuk,orta ve ya yuksek değerlerinden biri olmalı")
        self._kirilganlik_seviyesi=seviye
        self.stok_durumu_guncelle()

    # Kritik eşik değerini döndürür
    def kritik_esik_hesapla(self):
        esikler = {"dusuk": 8, "orta": 12, "yuksek": 20}
        return esikler[self._kirilganlik_seviyesi]

    # Depolama özeti değerini özel olarak döndürür
    def depolama_ozeti(self):
        return f"Hassas Ürün: {self.ad} | Konum: {self.bolum}/{self.raf} | Kırılganlık: {self.kirilganlik_seviyesi} | Kritik Eşik: {self.kritik_esik_hesapla()}"