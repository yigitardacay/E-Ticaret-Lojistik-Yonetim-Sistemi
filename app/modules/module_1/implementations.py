from .base import StockItemBase
from .exceptions import GecersizVeriHatasi


# Standart depo ürünlerinin kritik eşik ve depolama kurallarını yöneten alt sınıf
class StandardItem(StockItemBase):
    # Standart ürünü kritik eşik değeriyle başlatır
    def __init__(self, ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu, paketleme_turu=None, kritik_esik=None, *, package_type=None, critical_threshold=None):
        if package_type is not None:
            if paketleme_turu is not None:
                raise GecersizVeriHatasi("Paketleme türü yalnızca bir kez verilmelidir.")
            paketleme_turu = package_type
        if critical_threshold is not None:
            if kritik_esik is not None:
                raise GecersizVeriHatasi("Kritik eşik yalnızca bir kez verilmelidir.")
            kritik_esik = critical_threshold
        super().__init__(ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu)
        self._paketleme_turu = self._metin_dogrula(paketleme_turu, "paketleme_turu")
        self._kritik_esik = self._sayi_dogrula(kritik_esik, "kritik_esik")
        self.stok_durumu_guncelle()

    # Ürünün paketleme türünü döndürür
    @property
    def paketleme_turu(self):
        return self._paketleme_turu

    # Paketleme türünü boş olmayan metinle günceller
    @paketleme_turu.setter
    def paketleme_turu(self, yeni):
        self._paketleme_turu = self._metin_dogrula(yeni, "paketleme_turu")

    # Paketleme türünü İngilizce property adıyla sunar
    @property
    def package_type(self):
        return self.paketleme_turu

    # Paketleme türünü İngilizce property adıyla günceller
    @package_type.setter
    def package_type(self, yeni):
        self.paketleme_turu = yeni

    # Ürünün kritik eşik değerini döndürür
    @property
    def kritik_esik(self):
        return self._kritik_esik

    # Ürünün kritik eşik değerini doğrulayarak günceller
    @kritik_esik.setter
    def kritik_esik(self, yeni):
        self._kritik_esik = self._sayi_dogrula(yeni, "kritik_esik")
        self.stok_durumu_guncelle()

    # Kritik stok eşiğini İngilizce property adıyla sunar
    @property
    def critical_threshold(self):
        return self.kritik_esik

    # Kritik stok eşiğini İngilizce property adıyla doğrulayarak günceller
    @critical_threshold.setter
    def critical_threshold(self, yeni):
        self.kritik_esik = yeni

    # Ürünün kritik eşik değerini hesaplatır
    def kritik_esik_hesapla(self):
        return self.kritik_esik

    # Ürünün depolama özeti fonksiyonunda özetini döndürür
    def depolama_ozeti(self):
        return f"Standart Ürün: {self.ad} | Konum: {self.bolum}/{self.raf} | Paketleme Türü: {self.paketleme_turu}"

    # Standart ürünün stok yeterliliğine göre sevkiyat uygunluğunu kontrol eder
    def sevkiyat_uygun_mu(self, talep_adedi):
        if isinstance(talep_adedi, bool) or not isinstance(talep_adedi, int) or talep_adedi <= 0:
            raise GecersizVeriHatasi("Talep adedi pozitif tam sayı olmalı")
        return self.miktar >= talep_adedi


# Sıcaklık ve son kullanma tarihi hassasiyeti olan soğuk zincir ürünlerini yöneten alt sınıf
class ColdChainItem(StockItemBase):
    # Soğuk zincir ürününü sıcaklık ve son kullanma tarihi doğrulamasıyla başlatır
    def __init__(self, ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu, hedef_sicaklik=None, son_kullanma_tarihi=None):
        super().__init__(ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu)
        if isinstance(hedef_sicaklik, bool) or not isinstance(hedef_sicaklik, (int, float)) or not (-25 <= hedef_sicaklik <= 15):
            raise GecersizVeriHatasi("Hedef sıcaklık değeri -25 ile +15 derece arasında bir sayı olmalı.")
        self._hedef_sicaklik = hedef_sicaklik
        self._son_kullanma_tarihi = self._metin_dogrula(son_kullanma_tarihi, "son_kullanma_tarihi")
        self.stok_durumu_guncelle()

    # Saklama sıcaklığını İngilizce property adıyla döndürür
    @property
    def storage_temperature(self):
        return self.hedef_sicaklik

    # Saklama sıcaklığını İngilizce property adıyla doğrulayarak günceller
    @storage_temperature.setter
    def storage_temperature(self, yeni):
        self.hedef_sicaklik = yeni

    # Ürünün hedef sıcaklık değerini döndürür
    @property
    def hedef_sicaklik(self):
        return self._hedef_sicaklik

    # Ürünün hedef sıcaklık değerini değiştirir ve yeni değeri kontrol eder
    @hedef_sicaklik.setter
    def hedef_sicaklik(self, yeni):
        if isinstance(yeni, bool) or not isinstance(yeni, (int, float)) or not (-25 <= yeni <= 15):
            raise GecersizVeriHatasi("Hedef sıcaklık değeri -25 ile +15 derece arasında bir sayı olmalı.")
        self._hedef_sicaklik = yeni
        self.stok_durumu_guncelle()

    # Ölçülen ortam sıcaklığının hedef sıcaklığa +/- 2 derece yakın olup olmadığını kontrol eder
    def sicaklik_uygun_mu(self, olculen_sicaklik):
        if isinstance(olculen_sicaklik, bool) or not isinstance(olculen_sicaklik, (int, float)):
            raise GecersizVeriHatasi("Ölçülen sıcaklık değeri sayısal olmalı")
        if self._hedef_sicaklik - 2 <= olculen_sicaklik <= self._hedef_sicaklik + 2:
            return True
        return False

    # Soğuk zincir ürününün tek seferlik sevkiyat limiti ve stok yeterliliğini kontrol eder
    def sevkiyat_uygun_mu(self, talep_adedi):
        if isinstance(talep_adedi, bool) or not isinstance(talep_adedi, int) or talep_adedi <= 0:
            raise GecersizVeriHatasi("Talep adedi pozitif olmalı")
        return talep_adedi <= 50 and self.miktar >= talep_adedi

    # Ürünün son kullanma tarihini döndürür
    @property
    def son_kullanma_tarihi(self):
        return self._son_kullanma_tarihi

    # Ürünün son kullanma tarihini doğrulayarak günceller
    @son_kullanma_tarihi.setter
    def son_kullanma_tarihi(self, yeni):
        self._son_kullanma_tarihi = self._metin_dogrula(yeni, "son_kullanma_tarihi")

    # Ürünün özel kritik eşik hesapla metodunu döndürür
    def kritik_esik_hesapla(self):
        return 25 if self._hedef_sicaklik < 0 else 15

    # Ürünün özel metodu (depolama özeti) değerini döndürür
    def depolama_ozeti(self):
        return f"Soğuk Zincir Ürünü: {self.ad} | Konum: {self.bolum}/{self.raf} | Sıcaklık: {self.hedef_sicaklik}°C | SKT: {self.son_kullanma_tarihi}"


# Kırılganlık seviyesine göre kritik eşik belirleyen hassas ürünleri yöneten alt sınıf
class FragileItem(StockItemBase):
    # Hassas ürünü kırılganlık seviyesi değeriyle başlatır
    def __init__(self, ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu, kirilganlik_seviyesi=None):
        super().__init__(ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu)
        seviye = self._metin_dogrula(kirilganlik_seviyesi, "kirilganlik_seviyesi").lower()
        if seviye not in ("dusuk", "orta", "yuksek"):
            raise GecersizVeriHatasi("Değer (dusuk , orta veya yuksek) değerlerinden biri olmalı")
        self._kirilganlik_seviyesi = seviye
        self.stok_durumu_guncelle()

    # Kırılganlık seviyesi değerini döndürür
    @property
    def kirilganlik_seviyesi(self):
        return self._kirilganlik_seviyesi

    # Kırılganlık seviyesini değiştirmeye ve yeni değeri kontorl etmeye yarar
    @kirilganlik_seviyesi.setter
    def kirilganlik_seviyesi(self, seviye):
        seviye = self._metin_dogrula(seviye, "kirilganlik_seviyesi").lower()
        if seviye not in ("dusuk", "orta", "yuksek"):
            raise GecersizVeriHatasi("Kırılganlık seviyesi dusuk,orta ve ya yuksek değerlerinden biri olmalı")
        self._kirilganlik_seviyesi = seviye
        self.stok_durumu_guncelle()

    # Koruma seviyesini İngilizce property adıyla döndürür
    @property
    def protection_level(self):
        return self.kirilganlik_seviyesi

    # Koruma seviyesini İngilizce property adıyla doğrulayarak günceller
    @protection_level.setter
    def protection_level(self, yeni):
        self.kirilganlik_seviyesi = yeni

    # Kritik eşik değerini döndürür
    def kritik_esik_hesapla(self):
        esikler = {"dusuk": 8, "orta": 12, "yuksek": 20}
        return esikler[self._kirilganlik_seviyesi]

    # Depolama özeti değerini özel olarak döndürür
    def depolama_ozeti(self):
        return f"Hassas Ürün: {self.ad} | Konum: {self.bolum}/{self.raf} | Kırılganlık: {self.kirilganlik_seviyesi}"

    # Kırılganlık seviyesine göre üst üste istiflenebilecek maksimum koli sayısını döndürür
    def maksimum_istif_sayisi(self):
        istif = {"yuksek": 2, "orta": 4, "dusuk": 6}
        return istif[self._kirilganlik_seviyesi]

    # Kırılganlık seviyesine göre sevkiyat adet sınırını ve stok yeterliliğini kontrol eder
    def sevkiyat_uygun_mu(self, talep_adedi):
        if isinstance(talep_adedi, bool) or not isinstance(talep_adedi, int) or talep_adedi <= 0:
            raise GecersizVeriHatasi("Talep adedi pozitif olmalı")
        if self._kirilganlik_seviyesi == "yuksek":
            sinir = 10
        else:
            sinir = 25
        return talep_adedi <= sinir and self.miktar >= talep_adedi


# Yanıcı, aşındırıcı veya zehirli maddelerin güvenlik ve sevkiyat kurallarını yöneten alt sınıf
class HazardousItem(StockItemBase):
    # Tehlikeli madde ürününü tehlike sınıfı ve havalandırma şartıyla başlatır
    def __init__(self, ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu, tehlike_sinifi=None, havalandirma_gerekli=None):
        super().__init__(ad, urun_id, sku, raf, bolum, kategori, miktar, stok_durumu)
        sinif = self._metin_dogrula(tehlike_sinifi, "tehlike_sinifi").lower()
        if sinif not in ("yanici", "asindirici", "zehirli"):
            raise GecersizVeriHatasi("Tehlike sınıfı yanici, asindirici veya zehirli olmalı")
        if not isinstance(havalandirma_gerekli, bool):
            raise GecersizVeriHatasi("Havalandırma gerekliliği True veya False olmalı")
        self._tehlike_sinifi = sinif
        self._havalandirma_gerekli = havalandirma_gerekli
        self.stok_durumu_guncelle()

    # Ürünün tehlike sınıfını döndürür
    @property
    def tehlike_sinifi(self):
        return self._tehlike_sinifi

    # Ürünün tehlike sınıfını doğrulayarak günceller ve kritik eşiği yeniler
    @tehlike_sinifi.setter
    def tehlike_sinifi(self, yeni):
        sinif = self._metin_dogrula(yeni, "tehlike_sinifi").lower()
        if sinif not in ("yanici", "asindirici", "zehirli"):
            raise GecersizVeriHatasi("Tehlike sınıfı yanici, asindirici veya zehirli olmalı")
        self._tehlike_sinifi = sinif
        self.stok_durumu_guncelle()

    # Ürünün havalandırma gerektirip gerektirmediğini döndürür
    @property
    def havalandirma_gerekli(self):
        return self._havalandirma_gerekli

    # Havalandırma gerekliliği bilgisini doğrulayarak günceller
    @havalandirma_gerekli.setter
    def havalandirma_gerekli(self, yeni):
        if not isinstance(yeni, bool):
            raise GecersizVeriHatasi("Havalandırma gerekliliği True veya False olmalı")
        self._havalandirma_gerekli = yeni

    # Tehlike sınıfına göre güvenlik kritik stok eşiğini hesaplar
    def kritik_esik_hesapla(self):
        esikler = {"yanici": 20, "asindirici": 15, "zehirli": 25}
        return esikler[self._tehlike_sinifi]

    # Tehlikeli madde ürününün güvenlik ve depolama özetini döndürür
    def depolama_ozeti(self):
        if self._havalandirma_gerekli:
            havalandirma = "Gerekli"
        else:
            havalandirma = "Standart"
        return f"Tehlikeli Madde: {self.ad} | Konum: {self.bolum}/{self.raf} | Sınıf: {self._tehlike_sinifi} | Havalandırma: {havalandirma}"

    # Tehlikeli maddenin güvenlik şartı, tek seferlik sevkiyat limiti ve stoğunu kontrol eder
    def sevkiyat_uygun_mu(self, talep_adedi):
        if isinstance(talep_adedi, bool) or not isinstance(talep_adedi, int) or talep_adedi <= 0:
            raise GecersizVeriHatasi("Talep adedi pozitif olmalı")
        if self._tehlike_sinifi == "zehirli" and not self._havalandirma_gerekli:
            return False
        return talep_adedi <= 15 and self.miktar >= talep_adedi

    # Tehlike sınıfına göre depoda uygulanması gereken güvenlik talimatını döndürür
    def guvenlik_talimati(self):
        talimatlar = {
            "yanici": "Kıvılcım ve ısı kaynaklarından uzak tutunuz",
            "asindirici": "Aside dayanıklı kapalı kapta ve alt rafta saklayınız",
            "zehirli": "Sızdırmaz ambalaj ve aktif havalandırma ile depolayınız",
        }
        return talimatlar[self._tehlike_sinifi]


StandartUrun = StandardItem
SogukZincirUrunu = ColdChainItem
HassasUrun = FragileItem
TehlikeliMaddeUrunu = HazardousItem
