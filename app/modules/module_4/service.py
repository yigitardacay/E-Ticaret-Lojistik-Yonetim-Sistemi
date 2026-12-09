from app.modules.module_4.base import TemelIadeTalebi
from app.modules.module_4.repository import IadeDeposu
from app.modules.module_4.exceptions import (GecersizIadeVerisiHatasi, IadeBulunamadiHatasi, MukerrerIadeHatasi, IadeUygunlukHatasi)

# İade süreçlerini denetler ve raporlar.
class IadeServisi:

    # Servisi bir IadeDeposu nesnesi ile başlatır.
    def __init__(self, depo: IadeDeposu):
        if not isinstance(depo, IadeDeposu):
            raise GecersizIadeVerisiHatasi("Depo bir IadeDeposu nesnesi olmalıdır.", alan="depo")
        self._depo = depo
    
    # Talebin depoda olup olmadığını kontrol eder, varsa döndürür.
    def _talebi_getir(self, iade_id):
        iade = self._depo.id_ile_bul(iade_id)
        if iade is None:
            raise IadeBulunamadiHatasi(iade_id)
        return iade
        
    # Süre ve aktif talep kurallarını denetleyerek yeni iade talebi oluşturur.
    def iade_talebi_olustur(self, iade):
        if not isinstance(iade, TemelIadeTalebi):
            raise GecersizIadeVerisiHatasi("Sadece TemelIadeTalebi nesneleri ile talep oluşturulabilir.", alan="iade")

        if not TemelIadeTalebi.iade_suresi_icinde_mi(iade.teslimattan_gecen_gun):
            raise IadeUygunlukHatasi(f"{TemelIadeTalebi.MAKSIMUM_IADE_GUNU} günlük iade süresi dolduğu için talep oluşturulamaz.")

        onceki_talepler = self._depo.siparise_gore_filtrele(iade.siparis_id)
        for talep in onceki_talepler:
            if talep.durum != "REDDEDILDI":
                raise MukerrerIadeHatasi(iade.siparis_id)   
        self._depo.ekle(iade)
        return iade

    # Belirtilen ID'ye sahip iade talebini inceleme aşamasına alır.
    def talebi_incelemeye_al(self, iade_id):
        iade = self._talebi_getir(iade_id)
        iade.incelemeye_al()
        self._depo.guncelle(iade)
        return iade

    # Uygunluk koşullarını sağlayan iade talebini onaylar.
    def talebi_onayla(self, iade_id):
        iade = self._talebi_getir(iade_id)
        iade.onayla()
        self._depo.guncelle(iade)
        return iade

    # İade talebini belirtilen gerekçe notu ile reddeder.
    def talebi_reddet(self, iade_id, red_notu):
        iade = self._talebi_getir(iade_id)
        iade.reddet(red_notu)
        self._depo.guncelle(iade)
        return iade

    # Onaylanmamış iade talebini iptal ederek depodan siler.
    def talebi_iptal_et(self, iade_id):
        iade = self._talebi_getir(iade_id)
        if iade.durum == "ONAYLANDI":
            raise IadeUygunlukHatasi("Onaylanmış iade talebi iptal edilemez.")
        return self._depo.sil(iade_id)

    # İade taleplerini verilen kriterlere göre filtreleyerek listeler.
    def filtreli_listele(self, musteri_id=None, durum=None, iade_turu=None, tutar=None):
        return self._depo.gelismis_filtrele(musteri_id=musteri_id, durum=durum, iade_turu=iade_turu, tutar=tutar)
    
    # Müşteri özetini sözlük içinde döndürür.
    def musteri_ozeti_getir(self, musteri_id):
        if not TemelIadeTalebi.gecerli_kimlik_mi(musteri_id):
            raise GecersizIadeVerisiHatasi("Müşteri ID boş olmayan bir metin olmalıdır.", alan="musteri_id")
        temiz_id = musteri_id.strip()
        talepler = self._depo.musteriye_gore_filtrele(temiz_id)
        
        onaylanan_sayisi = 0
        toplam_geri_odeme = 0.0
        for iade in talepler:
            if iade.durum == "ONAYLANDI":
                onaylanan_sayisi += 1
                toplam_geri_odeme += iade.geri_odeme_tutari_hesapla()
        return{"musteri_id": temiz_id, "toplam_talep": len(talepler), "onaylanan_talep": onaylanan_sayisi, "toplam_geri_odeme": round(toplam_geri_odeme, 2)}        
    
    # Talebin iade süresini kontrol eder.
    def iade_suresi_kontrol_et(self, iade_id):
        iade = self._talebi_getir(iade_id)
        return TemelIadeTalebi.iade_suresi_icinde_mi(iade.teslimattan_gecen_gun)

    # İade nesnesinin türüne göre geri ödeme tutarını hesaplar.
    def ture_gore_geri_odeme_hesapla(self, iade_id):
        iade = self._talebi_getir(iade_id)
        return iade.geri_odeme_tutari_hesapla()

    # Girilen sebep metnini içeren iade taleplerini listeler.
    def nedene_gore_listele(self, sebep):
        if not isinstance(sebep, str) or not sebep.strip():
            raise GecersizIadeVerisiHatasi("Aranacak sebep boş olmayan bir metin olmalıdır.", alan="sebep")

        aranan = sebep.strip().lower()
        eslesenler = []
        for iade in self._depo.tumunu_getir():
            if aranan in iade.sebep.lower():
                eslesenler.append(iade)
        return eslesenler
    
    # Depodaki iade taleplerini nedenlerine göre sayarak sözlük olarak döndürür.
    def nedene_gore_sayim_yap(self):
        sayim = {}
        for iade in self._depo.tumunu_getir():
            sebep_anahtari = iade.sebep.strip().lower()
            sayim[sebep_anahtari] = sayim.get(sebep_anahtari, 0) + 1
        return sayim

    # Toplam sipariş sayısına göre iade oranı ve durum/tür dağılım raporu üretir.
    def iade_orani_raporu_uret(self, toplam_siparis_sayisi):
        if isinstance(toplam_siparis_sayisi, bool) or not isinstance(toplam_siparis_sayisi, int) or toplam_siparis_sayisi <= 0:
            raise GecersizIadeVerisiHatasi("Toplam sipariş sayısı pozitif bir tam sayı olmalıdır.", alan="toplam_siparis_sayisi")

        toplam_iade = self._depo.toplam_kayit_sayisi()
        iade_orani = round((toplam_iade / toplam_siparis_sayisi) * 100, 2)

        depo_durumlari = self._depo.durum_dagilimi()
        durum_dagilimi = {}
        for durum in TemelIadeTalebi.GECERLI_DURUMLAR:
            durum_dagilimi[durum] = depo_durumlari.get(durum, 0)

        tur_dagilimi = self._depo.tur_dagilimi()
        toplam_onaylanan_geri_odeme = 0.0
        for iade in self._depo.duruma_gore_filtrele("ONAYLANDI"):
            toplam_onaylanan_geri_odeme += iade.geri_odeme_tutari_hesapla()

        return {
            "toplam_siparis_sayisi": toplam_siparis_sayisi,
            "toplam_iade_talebi": toplam_iade,
            "iade_orani_yuzde": iade_orani,
            "durum_dagilimi": durum_dagilimi,
            "tur_dagilimi": tur_dagilimi,
            "toplam_onaylanan_geri_odeme": round(toplam_onaylanan_geri_odeme, 2)
        }