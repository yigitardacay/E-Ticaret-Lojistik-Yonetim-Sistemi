from app.modules.module_4.base import TemelIadeTalebi


# Hasarlı ürün iade taleplerini yöneten alt sınıf.
class HasarliUrunIadesi(TemelIadeTalebi):

    GECERLI_HASAR_SEVIYELERI = ("dusuk", "orta", "yuksek")

    # Hasarlı ürün iade talebini başlatır.
    def __init__(self, hasar_fotografi_url, hasar_seviyesi, kargo_tutanagi_var, iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun=0):
        super().__init__(iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun)
        self.hasar_fotografi_url = hasar_fotografi_url
        self.hasar_seviyesi = hasar_seviyesi
        self.kargo_tutanagi_var = kargo_tutanagi_var

    # Hasar fotoğrafı adresini döndürür.
    @property
    def hasar_fotografi_url(self):
        return self._hasar_fotografi_url

    # Hasar fotoğrafı adresini doğrulayarak günceller.
    @hasar_fotografi_url.setter
    def hasar_fotografi_url(self, url):
        if not isinstance(url, str) or not url.strip():
            raise ValueError("URL boş olmayan bir metin olmalıdır.")
        self._hasar_fotografi_url = url.strip()

    # Hasar seviyesini döndürür.
    @property
    def hasar_seviyesi(self):
        return self._hasar_seviyesi

    # Hasar seviyesini geçerli değerlere göre doğrular ve günceller.
    @hasar_seviyesi.setter
    def hasar_seviyesi(self, seviye):
        if seviye not in self.GECERLI_HASAR_SEVIYELERI:
            raise ValueError("Geçersiz hasar seviyesi")
        self._hasar_seviyesi = seviye

    # Kargo hasar tutanağı bilgisini döndürür.
    @property
    def kargo_tutanagi_var(self):
        return self._kargo_tutanagi_var

    # Kargo hasar tutanağı bilgisini doğrular ve günceller.
    @kargo_tutanagi_var.setter
    def kargo_tutanagi_var(self, tutanak):
        if not isinstance(tutanak, bool):
            raise ValueError("Kargo tutanağı bilgisi True veya False olmalıdır.")
        self._kargo_tutanagi_var = tutanak

    # Hasarlı üründe geri ödeme tutarını hesaplar.
    def geri_odeme_tutari_hesapla(self):
        return self.tutar
     # Hasarlı ürün iadesinin uygunluğunu denetler.
    def uygunluk_dogrula(self):
        if not self.iade_suresi_icinde_mi(self.teslimattan_gecen_gun):
            return False
        if not self.hasar_fotografi_url:
            return False
        if self.hasar_seviyesi == "yuksek" and not self.kargo_tutanagi_var:
            return False
        return True
   # İade türünü döndürür.
    def iade_turu_getir(self):
        return "HASARLI"
class YanlisUrunIadesi(TemelIadeTalebi):
    #Yanlış ürün iade talebini başlatır.
    def __init__(self, beklenen_urun, gelen_urun, paket_acilmis_mi, iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun=0):
        super().__init__(iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun)
        self.beklenen_urun=beklenen_urun
        self.gelen_urun=gelen_urun
        self.paket_acilmis_mi=paket_acilmis_mi
    
    #Beklenen ürünü döndürür.
    @property
    def beklenen_urun(self):
        return self._beklenen_urun
    
    #Beklenen ürün ifadesini kontrol eder ve günceller.
    @beklenen_urun.setter
    def beklenen_urun(self,urun):
        if not isinstance(urun,str) or not urun.strip():
            raise ValueError("Ürün metin olmalı ve boş olamaz")
        self._beklenen_urun=urun.strip()
    
    #Gelen ürünü döndürür.
    @property
    def gelen_urun(self):
        return self._gelen_urun
    
    #Gelen ürünün ifadesini kontrol eder ve günceller.
    @gelen_urun.setter
    def gelen_urun(self,g_urun):
        if not isinstance(g_urun,str) or not g_urun.strip():
            raise ValueError("Ürün metin olmalı ve boş olamaz")
        self._gelen_urun=g_urun.strip()
    
    #Paketin açılıp açılmadığını döndürür.
    @property
    def paket_acilmis_mi(self):
        return self._paket_acilmis_mi
    
    #Paketin açılıp açılmadığını kontrol eder ve günceller.
    @paket_acilmis_mi.setter
    def paket_acilmis_mi(self,acilmis_mi):
        if not isinstance(acilmis_mi,bool):
            raise ValueError("Açılmış mı True veya False olmalı.")
        self._paket_acilmis_mi=acilmis_mi
    
    #Geri ödeme tutarını döndürür.
    def geri_odeme_tutari_hesapla(self):
        return self.tutar
    
    #İade talebi için uygun mu diye kontrol edilir ve True veya False döndürür.
    def uygunluk_dogrula(self):
        if not self.iade_suresi_icinde_mi(self.teslimattan_gecen_gun):
            return False
        if self.gelen_urun.lower() == self.beklenen_urun.lower():
            return False
        if self.paket_acilmis_mi:
            return False
        return True
    
    #İade türünü döndürür.
    def iade_turu_getir(self):
        return "YANLIS_URUN"