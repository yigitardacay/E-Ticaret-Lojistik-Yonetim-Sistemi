from app.modules.module_4.base import TemelIadeTalebi
from app.modules.module_4.exceptions import GecersizIadeVerisiHatasi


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
            raise GecersizIadeVerisiHatasi("URL boş olmayan bir metin olmalıdır.", alan="hasar_fotografi_url")
        self._hasar_fotografi_url = url.strip()

    # Hasar seviyesini döndürür.
    @property
    def hasar_seviyesi(self):
        return self._hasar_seviyesi

    # Hasar seviyesini geçerli değerlere göre doğrular ve günceller.
    @hasar_seviyesi.setter
    def hasar_seviyesi(self, seviye):
        if seviye not in self.GECERLI_HASAR_SEVIYELERI:
            raise GecersizIadeVerisiHatasi("Geçersiz hasar seviyesi",alan="hasar_seviyesi")
        self._hasar_seviyesi = seviye

    # Kargo hasar tutanağı bilgisini döndürür.
    @property
    def kargo_tutanagi_var(self):
        return self._kargo_tutanagi_var

    # Kargo hasar tutanağı bilgisini doğrular ve günceller.
    @kargo_tutanagi_var.setter
    def kargo_tutanagi_var(self, tutanak):
        if not isinstance(tutanak, bool):
            raise GecersizIadeVerisiHatasi("Kargo tutanağı bilgisi True veya False olmalıdır.",alan="kargo_tutanagi_var")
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
    
    # Hasarlı ürün iadesi bilgilerini sözlük formatında döndürür.
    def sozluge_cevir(self):
        veri = super().sozluge_cevir()
        veri["hasar_fotografi_url"] = self.hasar_fotografi_url
        veri["hasar_seviyesi"] = self.hasar_seviyesi
        veri["kargo_tutanagi_var"] = self.kargo_tutanagi_var
        return veri

# Yanlış ürün iade taleplerini yöneten alt sınıftır.
class YanlisUrunIadesi(TemelIadeTalebi):
    # Yanlış ürün iade talebini başlatır.
    def __init__(self, beklenen_urun, gelen_urun, paket_acilmis_mi, iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun=0):
        super().__init__(iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun)
        self.beklenen_urun=beklenen_urun
        self.gelen_urun=gelen_urun
        self.paket_acilmis_mi=paket_acilmis_mi
    
    # Beklenen ürünü döndürür.
    @property
    def beklenen_urun(self):
        return self._beklenen_urun
    
    # Beklenen ürün ifadesini kontrol eder ve günceller.
    @beklenen_urun.setter
    def beklenen_urun(self,urun):
        if not isinstance(urun,str) or not urun.strip():
            raise GecersizIadeVerisiHatasi("Ürün metin olmalı ve boş olamaz",alan="beklenen_urun")
        self._beklenen_urun=urun.strip()
    
    # Gelen ürünü döndürür.
    @property
    def gelen_urun(self):
        return self._gelen_urun
    
    # Gelen ürünün ifadesini kontrol eder ve günceller.
    @gelen_urun.setter
    def gelen_urun(self,g_urun):
        if not isinstance(g_urun,str) or not g_urun.strip():
            raise GecersizIadeVerisiHatasi("Ürün metin olmalı ve boş olamaz",alan="gelen_urun")
        self._gelen_urun=g_urun.strip()
    
    # Paketin açılıp açılmadığını döndürür.
    @property
    def paket_acilmis_mi(self):
        return self._paket_acilmis_mi
    
    # Paketin açılıp açılmadığını kontrol eder ve günceller.
    @paket_acilmis_mi.setter
    def paket_acilmis_mi(self,acilmis_mi):
        if not isinstance(acilmis_mi,bool):
            raise GecersizIadeVerisiHatasi("Açılmış mı True veya False olmalı.",alan="paket_acilmis_mi")
        self._paket_acilmis_mi=acilmis_mi
    
    # Geri ödeme tutarını döndürür.
    def geri_odeme_tutari_hesapla(self):
        return self.tutar
    
    # İade talebi için uygun mu diye kontrol edilir, True veya False döndürür.
    def uygunluk_dogrula(self):
        if not self.iade_suresi_icinde_mi(self.teslimattan_gecen_gun):
            return False
        if self.gelen_urun.lower() == self.beklenen_urun.lower():
            return False
        if self.paket_acilmis_mi:
            return False
        return True
    
    # İade türünü döndürür.
    def iade_turu_getir(self):
        return "YANLIS_URUN"
    
    # Yanlış ürün iadesi bilgilerini sözlük formatında döndürür.
    def sozluge_cevir(self):
        veri = super().sozluge_cevir()
        veri["beklenen_urun"] = self.beklenen_urun
        veri["gelen_urun"] = self.gelen_urun
        veri["paket_acilmis_mi"] = self.paket_acilmis_mi
        return veri
# Müşteri tercihinden dolayı olan iade taleplerini yöneten alt sınıf.
class MusteriTercihiIadesi(TemelIadeTalebi):
    # Müşteri tercihi iade talebini başlatır.
    def __init__(self,ambalaj_bozulmus_mu,hijyen_urunu_mu,kargo_kesintisi, iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun=0):
        super().__init__(iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun)
        self.ambalaj_bozulmus_mu=ambalaj_bozulmus_mu
        self.hijyen_urunu_mu=hijyen_urunu_mu
        self.kargo_kesintisi=kargo_kesintisi
    
    # Ambalajın bozulmuş mu ifadesini döndürür.
    @property
    def ambalaj_bozulmus_mu(self):
        return self._ambalaj_bozulmus_mu
    
    # Ambalaj bozulmuş mu diye gelen değeri kontrol eder, eğer problem yoksa günceller.
    @ambalaj_bozulmus_mu.setter
    def ambalaj_bozulmus_mu(self,bozulmus_mu):
        if not isinstance(bozulmus_mu,bool):
            raise GecersizIadeVerisiHatasi("Boolean değer olmalı.",alan="ambalaj_bozulmus_mu")
        self._ambalaj_bozulmus_mu=bozulmus_mu
    
    # Hijyen ürünü mü ifadesini döndürür.
    @property
    def hijyen_urunu_mu(self):
        return self._hijyen_urunu_mu
    
    # Hijyen ürünü mü diye gelen değeri kontrol eder, eğer problem yoksa günceller.
    @hijyen_urunu_mu.setter
    def hijyen_urunu_mu(self,h_urunu_mu):
        if not isinstance(h_urunu_mu,bool):
            raise GecersizIadeVerisiHatasi("Boolean değer olmalı.",alan="hijyen_urunu_mu")
        self._hijyen_urunu_mu=h_urunu_mu
    
    # Kargo kesintisi ifadesini döndürür.
    @property
    def kargo_kesintisi(self):
        return self._kargo_kesintisi
    
    # Kargo kesintisi diye gelen değeri kontrol eder, eğer problem yoksa günceller.
    @kargo_kesintisi.setter
    def kargo_kesintisi(self,kesinti):
        if isinstance(kesinti,bool) or not isinstance(kesinti,(int,float)) or kesinti<0:
            raise GecersizIadeVerisiHatasi("Kesinti ücreti negatif olmayan bir sayı olmalıdır.", alan="kargo_kesintisi")
        self._kargo_kesintisi=kesinti
    
    # Kargo kesintisi düşülerek geri ödeme tutarını hesaplar.
    def geri_odeme_tutari_hesapla(self):
        return max(0, self.tutar - self.kargo_kesintisi)
    
    # İade talebi için uygun mu diye kontrol edilir, True veya False döndürür.
    def uygunluk_dogrula(self):
        if not self.iade_suresi_icinde_mi(self.teslimattan_gecen_gun):
            return False
        if self.ambalaj_bozulmus_mu:
            return False
        if self.hijyen_urunu_mu:
            return False
        return True
    # İade türünü döndürür.
    def iade_turu_getir(self):
        return "MUSTERI_TERCIHI"
    
    # Müşteri tercihi iadesi bilgilerini sözlük formatında döndürür.
    def sozluge_cevir(self):
        veri = super().sozluge_cevir()
        veri["ambalaj_bozulmus_mu"] = self.ambalaj_bozulmus_mu
        veri["hijyen_urunu_mu"] = self.hijyen_urunu_mu
        veri["kargo_kesintisi"] = self.kargo_kesintisi
        return veri
# Eksik ürün iadesi taleplerini yöneten alt sınıf.
class EksikUrunIadesi(TemelIadeTalebi):
    # Eksik ürün iadesi talebini başlatır.
    def __init__(self, siparis_edilen_adet, teslim_edilen_adet, iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun=0):
        super().__init__(iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun)
        self.siparis_edilen_adet=siparis_edilen_adet
        self.teslim_edilen_adet=teslim_edilen_adet
    
    # Sipariş edilen adeti döndürür.
    @property
    def siparis_edilen_adet(self):
        return self._siparis_edilen_adet
    
    # Sipariş edilen adet girdisi uygun mu diye kontrol eder, uygunsa günceller.
    @siparis_edilen_adet.setter
    def siparis_edilen_adet(self,s_adet):
        if isinstance(s_adet, bool) or not isinstance(s_adet, int) or s_adet<=0:
            raise GecersizIadeVerisiHatasi("Sipariş edilen adet pozitif tam sayı olmalıdır.", alan="siparis_edilen_adet")
        self._siparis_edilen_adet=s_adet
    
    # Teslim edilen adeti döndürür.
    @property
    def teslim_edilen_adet(self):
        return self._teslim_edilen_adet
    
    # Teslim edilen adet girdisi uygun mu diye kontrol eder, uygunsa günceller.
    @teslim_edilen_adet.setter
    def teslim_edilen_adet(self,t_adet):
        if isinstance(t_adet, bool) or not isinstance(t_adet, int) or t_adet<0:
            raise GecersizIadeVerisiHatasi("Teslim edilen adet negatif olmayan tam sayı olmalıdır.", alan="teslim_edilen_adet")
        if t_adet >= self.siparis_edilen_adet:
            raise GecersizIadeVerisiHatasi("Teslim edilen adet sipariş edilen adetten küçük olmalıdır.", alan="teslim_edilen_adet")
        self._teslim_edilen_adet = t_adet

    # Sipariş edilen adetten teslim edilen adeti çıkartarak eksik adeti döndürür.
    @property
    def eksik_adet(self):
        return self.siparis_edilen_adet - self.teslim_edilen_adet
    
    # Eksik ürün oranına göre geri ödeme tutarını hesaplar.
    def geri_odeme_tutari_hesapla(self):
        return round(self.tutar * (self.eksik_adet / self.siparis_edilen_adet), 2)
    
    # İade talebi için uygun mu diye kontrol edilir, True veya False döndürür.
    def uygunluk_dogrula(self):
        if not self.iade_suresi_icinde_mi(self.teslimattan_gecen_gun):
            return False
        if self.eksik_adet <= 0:
            return False
        return True
    
    # İade türünü döndürür.
    def iade_turu_getir(self):
        return "EKSIK_URUN"
    
    # Eksik ürün iadesi bilgilerini sözlük formatında döndürür.
    def sozluge_cevir(self):
        veri = super().sozluge_cevir()
        veri["siparis_edilen_adet"] = self.siparis_edilen_adet
        veri["teslim_edilen_adet"] = self.teslim_edilen_adet
        veri["eksik_adet"] = self.eksik_adet
        return veri

# Garanti kapsamı iadesi taleplerini yöneten alt sınıf.
class GarantiKapsamiIadesi(TemelIadeTalebi):
    # Garanti kapsamı iade talebini başlatır.
    def __init__(self, ariza_aciklamasi, servis_raporu_var_mi, garanti_suresi_ay, iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun=0):
        super().__init__(iade_id, siparis_id, musteri_id, tutar, sebep, teslimattan_gecen_gun)
        self.ariza_aciklamasi = ariza_aciklamasi
        self.servis_raporu_var_mi = servis_raporu_var_mi
        self.garanti_suresi_ay = garanti_suresi_ay
    
    # Arıza açıklamasını döndürür.
    @property
    def ariza_aciklamasi(self):
        return self._ariza_aciklamasi
    
    # Arıza açıklamasını kontrol eder, uygunsa günceller.
    @ariza_aciklamasi.setter
    def ariza_aciklamasi(self,aciklama):
        if not isinstance(aciklama, str) or not aciklama.strip():
            raise GecersizIadeVerisiHatasi("Arıza açıklaması boş olmayan metin olmalı.", alan="ariza_aciklamasi")
        self._ariza_aciklamasi = aciklama.strip()
    
    # Servis raporu bilgisini döndürür.
    @property
    def servis_raporu_var_mi(self):
        return self._servis_raporu_var_mi
    
    # "servis_raporu_var_mi" uygun mu diye kontrol eder, uygunsa günceller.
    @servis_raporu_var_mi.setter
    def servis_raporu_var_mi(self,var_mi):
        if not isinstance(var_mi, bool):
            raise GecersizIadeVerisiHatasi("Servis raporu boolean değer olmalı.", alan="servis_raporu_var_mi")
        self._servis_raporu_var_mi = var_mi

    # Garanti süresini döndürür.
    @property
    def garanti_suresi_ay(self):
        return self._garanti_suresi_ay
    
    # Garanti süresi ay uygun mu diye kontrol edilir, uygunsa günceller.
    @garanti_suresi_ay.setter
    def garanti_suresi_ay(self,ay):
        if isinstance(ay, bool) or not isinstance(ay, int) or ay<=0:
            raise GecersizIadeVerisiHatasi("Garanti süresi pozitif tam sayı olmalı", alan="garanti_suresi_ay")
        self._garanti_suresi_ay = ay   
    
    # Ürünün kalan garanti süresini gün cinsinden hesaplar.
    def kalan_garanti_gunu(self):
        return max(0, (self.garanti_suresi_ay * 30) - self.teslimattan_gecen_gun)
    
    # Garanti koşulları sağlanıyorsa tam geri ödeme tutarını döndürür.
    def geri_odeme_tutari_hesapla(self):
        if self.uygunluk_dogrula():
            return self.tutar
        return 0.0

    # İade talebi için uygun mu diye kontrol edilir, True veya False döndürür.
    def uygunluk_dogrula(self):
        if self.teslimattan_gecen_gun > self.garanti_suresi_ay * 30:
            return False
        if self.servis_raporu_var_mi == False:
            return False
        return True
    
    # İade türünü döndürür.
    def iade_turu_getir(self):
        return "GARANTI_KAPSAMI"
    
    # Garanti kapsamı iadesi bilgilerini sözlük formatında döndürür.
    def sozluge_cevir(self):
        veri = super().sozluge_cevir()
        veri["ariza_aciklamasi"] = self.ariza_aciklamasi
        veri["servis_raporu_var_mi"] = self.servis_raporu_var_mi
        veri["garanti_suresi_ay"] = self.garanti_suresi_ay
        veri["kalan_garanti_gunu"] = self.kalan_garanti_gunu()
        return veri