import math
from abc import ABC, abstractmethod
from datetime import datetime


# Tüm iade talepleri için temel soyut sınıf.
class TemelIadeTalebi(ABC):

    GECERLI_DURUMLAR = ("TALEP_EDILDI", "INCELENIYOR", "ONAYLANDI", "REDDEDILDI")
    MAKSIMUM_IADE_GUNU = 14

    # İade talebinin temel bilgilerini başlatır.
    def __init__(self, iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun=0):
        self._iade_id = iade_id
        self._siparis_id = siparis_id
        self._musteri_id = musteri_id
        self.tutar = tutar
        self.sebep = sebep
        self.teslimattan_gecen_gun = teslimattan_gecen_gun
        self._durum = "TALEP_EDILDI"
        self._talep_tarihi = datetime.now()
        self._red_notu = None

    # İade kimliğini döndürür.
    @property
    def iade_id(self):
        return self._iade_id

    # Sipariş kimliğini döndürür.
    @property
    def siparis_id(self):
        return self._siparis_id

    # Müşteri kimliğini döndürür.
    @property
    def musteri_id(self):
        return self._musteri_id

    # Siparişin orijinal tutarını döndürür.
    @property
    def tutar(self):
        return self._tutar

    # Tutarı doğrulayarak günceller.
    @tutar.setter
    def tutar(self, deger):
        if not self.gecerli_tutar_mi(deger):
            raise ValueError("Tutar sonlu ve pozitif bir sayı olmalıdır.")
        self._tutar = deger

    # Hesaplanan geri ödeme tutarını döndürür.
    @property
    def geri_odeme_tutari(self):
        return self.geri_odeme_tutari_hesapla()

    # İade talebinin güncel durumunu döndürür.
    @property
    def durum(self):
        return self._durum

    # Durumu yalnızca geçerli değerlerle günceller.
    def _durum_guncelle(self, yeni_durum):
        if yeni_durum not in self.GECERLI_DURUMLAR:
            raise ValueError(f"Geçersiz durum: {yeni_durum}. Geçerli durumlar: {self.GECERLI_DURUMLAR}")
        self._durum = yeni_durum

    # İade sebebini döndürür.
    @property
    def sebep(self):
        return self._sebep

    # İade sebebini boş olmayacak şekilde günceller.
    @sebep.setter
    def sebep(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise ValueError("İade sebebi boş olmayan bir metin olmalıdır.")
        self._sebep = deger.strip()

    # Reddedilme notunu döndürür.
    @property
    def red_notu(self):
        return self._red_notu

    # Teslimattan bu yana geçen gün sayısını döndürür.
    @property
    def teslimattan_gecen_gun(self):
        return self._teslimattan_gecen_gun

    # Teslimattan bu yana geçen gün sayısını doğrular ve günceller.
    @teslimattan_gecen_gun.setter
    def teslimattan_gecen_gun(self, deger):
        if isinstance(deger, bool) or not isinstance(deger, int) or deger < 0:
            raise ValueError("Teslimattan bu yana geçen gün sayısı negatif olmayan bir tam sayı olmalıdır.")
        self._teslimattan_gecen_gun = deger

    # İade talebinin oluşturulma tarihini döndürür.
    @property
    def talep_tarihi(self):
        return self._talep_tarihi

    # İade türüne göre geri ödeme tutarını hesaplar.
    @abstractmethod
    def geri_odeme_tutari_hesapla(self):
        pass

    # İade talebinin uygunluk koşullarını denetler.
    @abstractmethod
    def uygunluk_dogrula(self):
        pass

    # İade talebinin tür adını döndürür.
    @abstractmethod
    def iade_turu_getir(self):
        pass

    # Talebi inceleme (INCELENIYOR) aşamasına alır.
    def incelemeye_al(self):
        if self._durum != "TALEP_EDILDI":
            raise ValueError("Sadece TALEP_EDILDI durumundaki talepler incelemeye alınabilir.")
        self._durum_guncelle("INCELENIYOR")

    # Uygun olan iade talebini onaylar.
    def onayla(self):
        if self._durum not in ("TALEP_EDILDI", "INCELENIYOR"):
            raise ValueError("Sadece TALEP_EDILDI veya INCELENIYOR durumundaki talepler onaylanabilir.")
        if not self.uygunluk_dogrula():
            raise ValueError("İade talebi onay için uygun değil.")
        self._durum_guncelle("ONAYLANDI")

    # İade talebini gerekçe notuyla reddeder.
    def reddet(self, red_notu):
        if self._durum not in ("TALEP_EDILDI", "INCELENIYOR"):
            raise ValueError("Sadece TALEP_EDILDI veya INCELENIYOR durumundaki talepler reddedilebilir.")
        if not isinstance(red_notu, str) or not red_notu.strip():
            raise ValueError("Red notu boş olmayan bir metin olmalıdır.")
        self._durum_guncelle("REDDEDILDI")
        self._red_notu = red_notu.strip()

    # İade talebi bilgilerini sözlük formatında döndürür.
    def sozluge_cevir(self):
        return {
            "iade_id": self.iade_id,
            "siparis_id": self.siparis_id,
            "musteri_id": self.musteri_id,
            "tutar": self.tutar,
            "geri_odeme_tutari": self.geri_odeme_tutari,
            "durum": self.durum,
            "sebep": self.sebep,
            "red_notu": self.red_notu,
            "teslimattan_gecen_gun": self.teslimattan_gecen_gun,
            "talep_tarihi": self.talep_tarihi.isoformat(),
            "iade_turu": self.iade_turu_getir(),
        }

    # Geçerli tüm iade durumlarını döndürür.
    @classmethod
    def gecerli_durumlari_getir(cls):
        return cls.GECERLI_DURUMLAR

    # Geçen gün sayısının yasal iade süresinde olup olmadığını kontrol eder.
    @classmethod
    def iade_suresi_icinde_mi(cls, teslimattan_gecen_gun):
        if isinstance(teslimattan_gecen_gun, bool) or not isinstance(teslimattan_gecen_gun, int):
            return False
        return 0 <= teslimattan_gecen_gun <= cls.MAKSIMUM_IADE_GUNU

    # Verilen tutarın sonlu ve pozitif bir sayı olduğunu doğrular.
    @staticmethod
    def gecerli_tutar_mi(tutar):
        if isinstance(tutar, bool) or not isinstance(tutar, (int, float)):
            return False
        return math.isfinite(tutar) and tutar > 0

    # İade talebinin okunabilir metin özetini döndürür.
    def __str__(self):
        return f"[{self.durum}] {self.iade_id} | Sipariş: {self.siparis_id} | Tutar: {self.tutar} TL"

    # İade talebinin geliştirici odaklı temsilini döndürür.
    def __repr__(self):
        return (
            f"{self.__class__.__name__}(iade_id={self.iade_id!r}, "
            f"siparis_id={self.siparis_id!r}, musteri_id={self.musteri_id!r}, "
            f"tutar={self.tutar!r}, durum={self.durum!r})"
        )