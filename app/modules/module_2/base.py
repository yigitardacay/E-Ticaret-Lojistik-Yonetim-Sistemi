from abc import ABC, abstractmethod
from datetime import date
from datetime import datetime
# Siparişteki tek bir ürün satırını temsil eder
class SiparisKalemi:
    # Ürün satırını doğrulayarak oluşturur
    def __init__(self, stok_kodu, ad, birim_fiyat, adet):
        self.stok_kodu = stok_kodu
        self.ad = ad
        self.birim_fiyat = birim_fiyat
        self.adet = adet
    # stok kodu değerini döndürür
    @property
    def stok_kodu(self):
        return self._stok_kodu
    # stok kodu değerinin boş olmamasını sağlar
    @stok_kodu.setter
    def stok_kodu(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise ValueError("stok kodu boş olamaz.")
        self._stok_kodu = deger.strip()
    # Ürün adını döndürür
    @property
    def ad(self):
        return self._ad
    # Ürün adının boş olmamasını sağlar
    @ad.setter
    def ad(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise ValueError("Ürün adı boş olamaz.")
        self._ad = deger.strip()
    # Birim fiyatı döndürür
    @property
    def birim_fiyat(self):
        return self._birim_fiyat
    # Birim fiyatın sıfırdan büyük olmasını sağlar
    @birim_fiyat.setter
    def birim_fiyat(self, deger):
        self._birim_fiyat = SiparisTaban.tutar_dogrula(deger, "Birim fiyat", sifira_izin_ver=False)
    # Adedi döndürür
    @property
    def adet(self):
        return self._adet
    # Adedin pozitif tam sayı olmasını sağlar
    @adet.setter
    def adet(self, deger):
        if isinstance(deger, bool) or not isinstance(deger, int):
            raise ValueError("Adet tam sayı olmalıdır.")
        if deger <= 0:
            raise ValueError("Adet sıfırdan büyük olmalıdır.")
        self._adet = deger
    # Satırın toplam tutarını hesaplar
    @property
    def satir_toplami(self):
        return round(self._birim_fiyat * self._adet, 2)
    # Satırı sözlüğe çevirir
    def sozluge_cevir(self):
        return {"stok_kodu": self._stok_kodu, "ad": self._ad, "birim_fiyat": self._birim_fiyat, "adet": self._adet}
    # Sözlükten ürün satırı üretir
    @classmethod
    def sozlukten_olustur(cls, veri):
        try:
            return cls(veri["stok_kodu"], veri["ad"], veri["birim_fiyat"], veri["adet"])
        except (KeyError, TypeError) as hata:
            raise ValueError(f"Geçersiz ürün satırı: {hata}") from hata
    # Satırın okunabilir gösterimini verir
    def __repr__(self):
        return f"SiparisKalemi(stok_kodu={self._stok_kodu!r}, adet={self._adet})"
# Depo modülüyle konuşmak için soyut stok arayüzü
class StokArayuzuTaban(ABC):
    # Verilen stok kodun'dan istenen adet var mı kontrol eder
    @abstractmethod
    def stok_var_mi(self, stok_kodu, adet):
        pass
    # Stoktan verilen adedi düşürür
    @abstractmethod
    def stok_azalt(self, stok_kodu, adet):
        pass
    # Stoğa verilen adedi geri ekler
    @abstractmethod
    def stok_artir(self, stok_kodu, adet):
        pass
    # Tüm sipariş türlerinin ortak soyut atası
class SiparisTaban(ABC):
    TESLIMAT_GUNU = 1
    GECERLI_DURUMLAR = ("olusturuldu", "onaylandı", "paketlendi", "iptal edildi")
    GECISLER = {"olusturuldu": ("onaylandı", "iptal edildi"),"onaylandı": ("paketlendi", "iptal edildi"),"paketlendi": ("iptal edildi",),"iptal edildi": (),}
    # Siparişi doğrulayarak oluşturur
    def __init__(self, siparis_no, musteri_adi, urunler, siparis_tarihi=None, kargo_ucreti=0.0):
        if not isinstance(siparis_no, str) or not siparis_no.strip():
            raise ValueError("Sipariş ID boş olamaz.")
        self._siparis_no = siparis_no.strip()
        self.musteri_adi = musteri_adi
        self._urunler = []
        self._durum = "olusturuldu"
        self._gecmis = [("olusturuldu", datetime.now())]
        self.siparis_tarihi = siparis_tarihi if siparis_tarihi is not None else date.today()
        self.kargo_ucreti = kargo_ucreti
        self._urunleri_ayarla(urunler)
    # Sipariş ID'sini döndürür
    @property
    def siparis_no(self):
        return self._siparis_no
    # Müşteri adını döndürür
    @property
    def musteri_adi(self):
        return self._musteri_adi
    # Müşteri adının boş olmamasını sağlar
    @musteri_adi.setter
    def musteri_adi(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise ValueError("Müşteri adı boş olamaz.")
        self._musteri_adi = " ".join(deger.split())
    # Ürün satırlarının değiştirilemez kopyasını verir
    @property
    def urunler(self):
        return tuple(self._urunler)
    # Sipariş tarihini döndürür
    @property
    def siparis_tarihi(self):
        return self._siparis_tarihi
    # Sipariş tarihini tarih, datetime veya ISO metni olarak kabul eder
    @siparis_tarihi.setter
    def siparis_tarihi(self, deger):
        self._siparis_tarihi = self.tarih_coz(deger)
    # Güncel durumu döndürür
    @property
    def durum(self):
        return self._durum
    # Durumu yalnızca izin verilen geçişlerle değiştirir
    @durum.setter
    def durum(self, yeni_durum):
        if yeni_durum not in self.GECERLI_DURUMLAR:
            raise ValueError(f"Geçersiz durum: {yeni_durum}")
        if not self.gecis_gecerli_mi(self._durum, yeni_durum):
            raise ValueError(f"{self._durum} durumundan {yeni_durum} durumuna geçilemez.")
        self._durum = yeni_durum
        self._gecmis.append((yeni_durum, datetime.now()))
    # Durum geçmişinin kopyasını verir
    @property
    def gecmis(self):
        return list(self._gecmis)
    # Ürünlerin ara toplamını hesaplar
    @property
    def ara_toplam(self):
        return round(sum(kalem.satir_toplami for kalem in self._urunler), 2)
    # Türüne göre hesaplanan genel toplamı verir
    @property
    def toplam_tutar(self):
        return self.toplam_hesapla()
    # Ortak kargo ücretini döndürür
    @property
    def kargo_ucreti(self):
        return self._kargo_ucreti
    # Kargo ücretinin negatif olmamasını sağlar
    @kargo_ucreti.setter
    def kargo_ucreti(self, deger):
        self._kargo_ucreti = self.tutar_dogrula(deger, "Kargo ücreti")
    # Ara toplam, kargo ve türe özgü ek tutarı toplar
    def toplam_hesapla(self):
        return round(self.ara_toplam + self.kargo_ucreti_hesapla() + self.ek_tutar_hesapla(), 2)
    # Ortak kargo ücretini verir
    def kargo_ucreti_hesapla(self):
        return self._kargo_ucreti
    # Türe özgü ek ücreti veya indirimi hesaplar
    @abstractmethod
    def ek_tutar_hesapla(self):
        pass
    # Tahmini teslimat süresini gün olarak verir
    def tahmini_teslimat_gunu_getir(self):
        return self.TESLIMAT_GUNU
    # Türe özgü teslimat açıklamasını verir
    @abstractmethod
    def teslimat_aciklamasi_getir(self):
        pass
    # Sipariş türünün kısa adını verir
    @abstractmethod
    def siparis_turu_getir(self):
        pass
    # Alt sınıfa özgü alanları sözlük olarak verir
    def _ek_alanlar(self):
        return {}
    # Ürün listesini doğrulayıp siparişe yükler
    def _urunleri_ayarla(self, urunler):
        if not isinstance(urunler, (list, tuple)) or len(urunler) == 0:
            raise ValueError("Sipariş en az bir ürün içermelidir.")
        for kalem in urunler:
            self._urunu_birlestir(kalem)
    # Aynı stok kodu varsa adetleri birleştirerek ürünü ekler
    def _urunu_birlestir(self, kalem):
        if not isinstance(kalem, SiparisKalemi):
            raise ValueError("Ürün satırı SiparisKalemi olmalıdır.")
        for sira, mevcut in enumerate(self._urunler):
            if mevcut.stok_kodu == kalem.stok_kodu:
                birlesmis = SiparisKalemi(mevcut.stok_kodu, mevcut.ad, mevcut.birim_fiyat, mevcut.adet + kalem.adet)
                self._urunler[sira] = birlesmis
                return
        self._urunler.append(kalem)
    # Yalnızca created durumundaki siparişe ürün ekler
    def urun_ekle(self, kalem):
        if self._durum != "olusturuldu":
            raise ValueError("Yalnızca olusutruldu durumundaki siparişe ürün eklenebilir.")
        self._urunu_birlestir(kalem)
    # Yalnızca created durumundaki siparişten ürün çıkarır
    def urun_cikar(self, stok_kodu):
        if self._durum != "olusturuldu":
            raise ValueError("Yalnızca olusturuldu durumundaki siparişten ürün çıkarılabilir.")
        kalan = [kalem for kalem in self._urunler if kalem.stok_kodu != stok_kodu]
        if len(kalan) == len(self._urunler):
            raise ValueError(f"Siparişte {stok_kodu} stok kod'lu ürün yok.")
        if not kalan:
            raise ValueError("Siparişteki son ürün çıkarılamaz.")
        self._urunler = kalan
    # Siparişi onaylar
    def onayla(self):
        self.durum = "onaylandı"
    # Siparişi paketlenmiş yapar
    def paketle(self):
        self.durum = "paketlendi"
    # Siparişi iptal eder
    def iptal_et(self):
        self.durum = "iptal edildi"
    # Sipariş iptal edilmediyse True döner
    def aktif_mi(self):
        return self._durum != "iptal edildi"
