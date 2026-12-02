from datetime import date
from .base import SiparisKalemi, SiparisTaban, StokArayuzuTaban
# Standart teslimatlı sipariş türünü oluşturur
class StandartSiparis(SiparisTaban):
    # Standart siparişi teslimat süresi ve kargo ücretiyle oluşturur
    def __init__(self, siparis_no, musteri_adi, urunler, siparis_tarihi=None, teslimat_gunu=5, kargo_ucreti=0.0):
        super().__init__(siparis_no, musteri_adi, urunler, siparis_tarihi, kargo_ucreti)
        self.teslimat_gunu = teslimat_gunu
    # Teslimat süresini gün olarak döndürür
    @property
    def teslimat_gunu(self):
        return self._teslimat_gunu
    # Teslimat süresinin pozitif tam sayı olmasını sağlar
    @teslimat_gunu.setter
    def teslimat_gunu(self, deger):
        if isinstance(deger, bool) or not isinstance(deger, int) or deger <= 0:
            raise ValueError("Teslimat süresi pozitif tam sayı olmalıdır.")
        self._teslimat_gunu = deger
    # Standart siparişte ek ücret veya indirim yoktur
    def ek_tutar_hesapla(self):
        return 0.0
    # Standart teslimat süresini verir
    def tahmini_teslimat_gunu_getir(self):
        return self._teslimat_gunu
    # Standart teslimatın açıklamasını verir
    def teslimat_aciklamasi_getir(self):
        return f"standart teslimat {self._teslimat_gunu} gün"
    # Tür adını verir
    def siparis_turu_getir(self):
        return "standart"
    # Standart siparişe özgü alanları verir
    def _ek_alanlar(self):
        return {"teslimat_gunu": self._teslimat_gunu}
    # Sözlükten standart sipariş parametrelerini okur
    @classmethod
    def _ek_alanlari_sozlukten_oku(cls, veri):
        return {"teslimat_gunu": veri.get("teslimat_gunu", 5)}
# Hızlı teslimatlı ve ek ücretli sipariş türü
class HizliSiparis(SiparisTaban):
    TESLIMAT_GUNU = 1
    # Hızlı siparişi hızlı teslimat ücretiyle oluşturur
    def __init__(self, siparis_no, musteri_adi, urunler, siparis_tarihi=None, hizli_teslimat_ucreti=0.0, kargo_ucreti=0.0):
        super().__init__(siparis_no, musteri_adi, urunler, siparis_tarihi, kargo_ucreti)
        self.hizli_teslimat_ucreti = hizli_teslimat_ucreti
    # Hızlı teslimat ücretini döndürür
    @property
    def hizli_teslimat_ucreti(self):
        return self._hizli_teslimat_ucreti
    # Hızlı teslimat ücretinin negatif olmamasını sağlar
    @hizli_teslimat_ucreti.setter
    def hizli_teslimat_ucreti(self, deger):
        self._hizli_teslimat_ucreti = self.tutar_dogrula(deger, "Hızlı teslimat ücreti")
    # Hızlı teslimat ücretini ek tutar olarak verir
    def ek_tutar_hesapla(self):
        return self._hizli_teslimat_ucreti
    # Hızlı teslimatın açıklamasını verir
    def teslimat_aciklamasi_getir(self):
        return "hızlı teslimat, ertesi gün kapınızda"
    # Tür adını verir
    def siparis_turu_getir(self):
        return "hizli"
    # Hızlı siparişe özgü alanları verir
    def _ek_alanlar(self):
        return {"hizli_teslimat_ucreti": self._hizli_teslimat_ucreti}
    # Sözlükten hızlı sipariş parametrelerini okur
    @classmethod
    def _ek_alanlari_sozlukten_oku(cls, veri):
        return {"hizli_teslimat_ucreti": veri.get("hizli_teslimat_ucreti", 0.0)}
# Kurumsal indirimli sipariş türü
class KurumsalSiparis(SiparisTaban):
    EN_FAZLA_INDIRIM_ORANI = 0.5
    TESLIMAT_GUNU = 3
    # Kurumsal siparişi şirket adı ve indirim oranıyla oluşturur
    def __init__(self, siparis_no, musteri_adi, urunler, sirket_adi, siparis_tarihi=None, indirim_orani=0.0, kargo_ucreti=0.0):
        super().__init__(siparis_no, musteri_adi, urunler, siparis_tarihi, kargo_ucreti)
        self.sirket_adi = sirket_adi
        self.indirim_orani = indirim_orani
    # Şirket adını döndürür
    @property
    def sirket_adi(self):
        return self._sirket_adi
    # Şirket adının boş olmamasını sağlar
    @sirket_adi.setter
    def sirket_adi(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise ValueError("Şirket adı boş olamaz.")
        self._sirket_adi = deger.strip()
    # İndirim oranını döndürür
    @property
    def indirim_orani(self):
        return self._indirim_orani
    # İndirim oranını 0 ile en yüksek oran arasında tutar
    @indirim_orani.setter
    def indirim_orani(self, deger):
        oran = self.tutar_dogrula(deger, "İndirim oranı")
        if oran > self.EN_FAZLA_INDIRIM_ORANI:
            raise ValueError(f"İndirim oranı en fazla {self.EN_FAZLA_INDIRIM_ORANI} olabilir.")
        self._indirim_orani = oran
    # Uygulanan indirim tutarını hesaplar
    @property
    def indirim_tutari(self):
        return round(self.ara_toplam * self._indirim_orani, 2)
    # İndirimi eksi ek tutar olarak verir
    def ek_tutar_hesapla(self):
        return -self.indirim_tutari
    # Kurumsal teslimatın açıklamasını verir
    def teslimat_aciklamasi_getir(self):
        return f"kurumsal teslimat {self.TESLIMAT_GUNU} gün, %{self._indirim_orani * 100:.0f} indirimli"
    # Tür adını verir
    def siparis_turu_getir(self):
        return "kurumsal"
    # Kurumsal siparişe özgü alanları verir
    def _ek_alanlar(self):
        return {"sirket_adi": self._sirket_adi, "indirim_orani": self._indirim_orani}
    # Sözlükten kurumsal sipariş parametrelerini okur
    @classmethod
    def _ek_alanlari_sozlukten_oku(cls, veri):
        return {"sirket_adi": veri["sirket_adi"], "indirim_orani": veri.get("indirim_orani", 0.0)}
# Stok bilgisini bellekteki bir sözlükte tutan stok arayüzü
class BellekStokArayuzu(StokArayuzuTaban):
    # Başlangıç stoklarını dışarıdan alır
    def __init__(self, stok):
        if not isinstance(stok, dict):
            raise ValueError("Stok verisi sözlük olmalıdır.")
        self._stok = {}
        for stok_kodu, adet in stok.items():
            self._adet_yaz(stok_kodu, adet)
    # stok kodu için stok miktarını doğrulayıp yazar
    def _adet_yaz(self, stok_kodu, adet):
        if isinstance(adet, bool) or not isinstance(adet, int) or adet < 0:
            raise ValueError(f"{stok_kodu} için stok miktarı geçersiz.")
        self._stok[stok_kodu] = adet
    # stok kodu için mevcut stok miktarını verir
    def adet_getir(self, stok_kodu):
        return self._stok.get(stok_kodu, 0)
 # Yeterli stok olup olmadığını söyler
    def stok_var_mi(self, stok_kodu, adet):
        return self._stok.get(stok_kodu, 0) >= adet
    # Stoktan düşer, yetmezse hata verir
    def stok_azalt(self, stok_kodu, adet):
        if not self.stok_var_mi(stok_kodu, adet):
            raise ValueError(f"{stok_kodu} için yeterli stok yok.")
        self._stok[stok_kodu] -= adet
    # Stoğa geri ekler
    def stok_artir(self, stok_kodu, adet):
        self._stok[stok_kodu] = self._stok.get(stok_kodu, 0) + adet
