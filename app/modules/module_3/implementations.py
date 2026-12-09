from .base import Gonderi
from .constants import TasimaLimitleri
from .exceptions import KargoHatasi

       
class StandartKargo(Gonderi):
    TABAN_UCRET = 45.0
    BIRIM_FIYAT = 8.5

    def __init__(self,takip_no,siparis_no,gonderici_tipi,kimlik_no,alici_ad,varis_ili,agirlik_kg,en_cm,boy_cm,yukseklik_cm,beyan_degeri_tl,icerik_kategorisi,irsaliye_no=None,subeden_teslim=False,):
        self.subeden_teslim = subeden_teslim
        super().__init__(takip_no, siparis_no, gonderici_tipi, kimlik_no, alici_ad,varis_ili, agirlik_kg, en_cm, boy_cm, yukseklik_cm,beyan_degeri_tl, icerik_kategorisi, irsaliye_no)
    def ucret_hesapla(self):
        tutar = self.TABAN_UCRET + (self.ucretlendirme_birimi * self.BIRIM_FIYAT)
        if self.subeden_teslim:
            tutar = tutar * 0.85
        return round(tutar, 2)

    def kabul_sartlarini_denetle(self):
        if self.icerik_kategorisi in TasimaLimitleri.FERAGAT_GEREKTIRENLER and not self._feragat_onayli:
            raise KargoHatasi("Bu içerik için sorumluluk feragatnamesi onayı şarttır.", self.takip_no)
        return True

    def teslimat_suresi_saat(self):
        return 72
class KapidaOdemeliKargo(Gonderi):
    TABAN_UCRET = 60.0
    BIRIM_FIYAT = 9.0

    def __init__(
        self, takip_no, siparis_no, gonderici_tipi, kimlik_no, alici_ad,
        varis_ili, agirlik_kg, en_cm, boy_cm, yukseklik_cm,
        beyan_degeri_tl, icerik_kategorisi, tahsilat_tutari, irsaliye_no=None
    ):
        self.tahsilat_tutari = tahsilat_tutari
        super().__init__(
            takip_no, siparis_no, gonderici_tipi, kimlik_no, alici_ad,
            varis_ili, agirlik_kg, en_cm, boy_cm, yukseklik_cm,
            beyan_degeri_tl, icerik_kategorisi, irsaliye_no
        )

    def ucret_hesapla(self):
        tutar = self.TABAN_UCRET + (self.ucretlendirme_birimi * self.BIRIM_FIYAT) + 25.0
        return round(tutar, 2)

    def kabul_sartlarini_denetle(self):
        if self.tahsilat_tutari > 5000.0:
            raise KargoHatasi("Kapıda ödeme tahsilat tutarı 5000 TL'yi geçemez.", self.takip_no)
        return True

    def teslimat_suresi_saat(self):
        return 72
class EkspresKargo(Gonderi):
    TABAN_UCRET = 110.0
    BIRIM_FIYAT = 16.0

    def __init__(self,takip_no,siparis_no,gonderici_tipi,kimlik_no,alici_ad,varis_ili,agirlik_kg,en_cm,boy_cm,yukseklik_cm,beyan_degeri_tl,icerik_kategorisi,irsaliye_no=None,hiz_katsayisi=1.25,):
        self.hiz_katsayisi = hiz_katsayisi
        super().__init__(takip_no, siparis_no, gonderici_tipi, kimlik_no, alici_ad,varis_ili, agirlik_kg, en_cm, boy_cm, yukseklik_cm,beyan_degeri_tl, icerik_kategorisi, irsaliye_no)

    def ucret_hesapla(self):
        tutar = (self.TABAN_UCRET + (self.ucretlendirme_birimi * self.BIRIM_FIYAT)) * self.hiz_katsayisi
        return round(tutar, 2)

    def kabul_sartlarini_denetle(self):
        if self.icerik_kategorisi == "batarya":
            raise KargoHatasi("Ekspres hava kargoda batarya taşınamaz.", self.takip_no)
        return True

    def teslimat_suresi_saat(self):
        return 24


class SogukZincirKargo(Gonderi):
    TABAN_UCRET = 140.0
    BIRIM_FIYAT = 14.0

    def __init__(self,takip_no,siparis_no,gonderici_tipi,kimlik_no,alici_ad,varis_ili,agirlik_kg,en_cm,boy_cm,yukseklik_cm,beyan_degeri_tl,icerik_kategorisi,sicaklik_c,termal_kutu_var,irsaliye_no=None,):
        self.sicaklik_c = sicaklik_c
        self.termal_kutu_var = termal_kutu_var
        super().__init__(takip_no, siparis_no, gonderici_tipi, kimlik_no, alici_ad,varis_ili, agirlik_kg, en_cm, boy_cm, yukseklik_cm,beyan_degeri_tl, icerik_kategorisi, irsaliye_no)

    def ucret_hesapla(self):
        sogutma_farki = 65.0 if self.sicaklik_c <= 0 else 35.0
        tutar = self.TABAN_UCRET + (self.ucretlendirme_birimi * self.BIRIM_FIYAT) + sogutma_farki
        return round(tutar, 2)

    def kabul_sartlarini_denetle(self):
        if not self.termal_kutu_var:
            raise KargoHatasi("Soğuk zincir kargoda termal kutu zorunludur.", self.takip_no)
        return True

    def teslimat_suresi_saat(self):
        return 36


class KirilganKargo(Gonderi):
    TABAN_UCRET = 95.0
    BIRIM_FIYAT = 12.0

    def __init__(self,takip_no,siparis_no,gonderici_tipi,kimlik_no,alici_ad,varis_ili,agirlik_kg,en_cm,boy_cm,yukseklik_cm,beyan_degeri_tl,icerik_kategorisi,ozel_ambalaj_var,irsaliye_no=None):
        self.ozel_ambalaj_var = ozel_ambalaj_var
        super().__init__(takip_no, siparis_no, gonderici_tipi, kimlik_no, alici_ad,varis_ili, agirlik_kg, en_cm, boy_cm, yukseklik_cm,beyan_degeri_tl, icerik_kategorisi, irsaliye_no)

    def ucret_hesapla(self):
        sigorta = self.beyan_degeri_tl * 0.02
        tutar = self.TABAN_UCRET + (self.ucretlendirme_birimi * self.BIRIM_FIYAT) + sigorta
        return round(tutar, 2)

    def kabul_sartlarini_denetle(self):
        if not self.ozel_ambalaj_var:
            raise KargoHatasi("Kırılgan kargoda koruyucu özel ambalaj zorunludur.", self.takip_no)
        return True

    def teslimat_suresi_saat(self):
        return 48