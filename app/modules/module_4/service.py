from app.modules.module_4.base import TemelIadeTalebi
from app.modules.module_4.repository import IadeDeposu


# İade süreçlerini denetler ve raporlar.
class IadeServisi:

    # Servisi bir IadeDeposu nesnesi ile başlatır.
    def __init__(self, depo: IadeDeposu):
        if not isinstance(depo, IadeDeposu):
            raise TypeError("Depo bir IadeDeposu nesnesi olmalıdır.")
        self._depo = depo

    # Süre ve aktif talep kurallarını denetleyerek yeni iade talebi oluşturur.
    def iade_talebi_olustur(self, iade):
        if not isinstance(iade, TemelIadeTalebi):
            raise TypeError("Sadece TemelIadeTalebi nesneleri ile talep oluşturulabilir.")

        if not TemelIadeTalebi.iade_suresi_icinde_mi(iade.teslimattan_gecen_gun):
            raise ValueError(f"{TemelIadeTalebi.MAKSIMUM_IADE_GUNU} günlük iade süresi dolduğu için talep oluşturulamaz.")

        onceki_talepler = self._depo.siparise_gore_filtrele(iade.siparis_id)
        for talep in onceki_talepler:
            if talep.durum != "REDDEDILDI":
                raise ValueError("Bu sipariş için zaten aktif veya onaylanmış bir iade talebi var.")

        self._depo.ekle(iade)
        return iade

    # Belirtilen ID'ye sahip iade talebini inceleme aşamasına alır.
    def talebi_incelemeye_al(self, iade_id):
        iade = self._depo.id_ile_bul(iade_id)
        if iade is None:
            raise ValueError("İncelemeye alınacak iade talebi bulunamadı.")

        iade.incelemeye_al()
        self._depo.guncelle(iade)
        return iade

    # Uygunluk koşullarını sağlayan iade talebini onaylar.
    def talebi_onayla(self, iade_id):
        iade = self._depo.id_ile_bul(iade_id)
        if iade is None:
            raise ValueError("Onaylanacak iade talebi bulunamadı.")

        iade.onayla()
        self._depo.guncelle(iade)
        return iade

    # İade talebini .
    def talebi_reddet(self, iade_id, red_notu):
        iade = self._depo.id_ile_bul(iade_id)
        if iade is None:
            raise ValueError("Reddedilecek iade talebi bulunamadı.")

        iade.reddet(red_notu)
        self._depo.guncelle(iade)
        return iade

    # Talebin iade süresini kontrol eder.
    def iade_suresi_kontrol_et(self, iade_id):
        iade = self._depo.id_ile_bul(iade_id)
        if iade is None:
            raise ValueError("Süre kontrolü yapılacak iade talebi bulunamadı.")

        return TemelIadeTalebi.iade_suresi_icinde_mi(iade.teslimattan_gecen_gun)

    # İade nesnesinin türüne göre geri ödeme tutarını hesaplar.
    def ture_gore_geri_odeme_hesapla(self, iade_id):
        iade = self._depo.id_ile_bul(iade_id)
        if iade is None:
            raise ValueError("Geri ödeme hesaplanacak iade talebi bulunamadı.")

        return iade.geri_odeme_tutari_hesapla()

    # Girilen sebep metnini içeren iade taleplerini listeler.
    def nedene_gore_listele(self, sebep):
        if not isinstance(sebep, str) or not sebep.strip():
            raise ValueError("Aranacak sebep boş olmayan bir metin olmalıdır.")

        aranan = sebep.strip().lower()
        eslesenler = []
        for iade in self._depo.tumunu_getir():
            if aranan in iade.sebep.lower():
                eslesenler.append(iade)
        return eslesenler

    # Toplam sipariş sayısına göre iade oranı ve durum/tür dağılım raporu üretir.
    def iade_orani_raporu_uret(self, toplam_siparis_sayisi):
        if isinstance(toplam_siparis_sayisi, bool) or not isinstance(toplam_siparis_sayisi, int) or toplam_siparis_sayisi <= 0:
            raise ValueError("Toplam sipariş sayısı pozitif bir tam sayı olmalıdır.")

        tum_iadeler = self._depo.tumunu_getir()
        toplam_iade = len(tum_iadeler)
        iade_orani = round((toplam_iade / toplam_siparis_sayisi) * 100, 2)

        durum_dagilimi = {}
        for durum in TemelIadeTalebi.GECERLI_DURUMLAR:
            durum_dagilimi[durum] = len(self._depo.duruma_gore_filtrele(durum))

        tur_dagilimi = {}
        toplam_onaylanan_geri_odeme = 0.0
        for iade in tum_iadeler:
            tur = iade.iade_turu_getir()
            tur_dagilimi[tur] = tur_dagilimi.get(tur, 0) + 1
            if iade.durum == "ONAYLANDI":
                toplam_onaylanan_geri_odeme += iade.geri_odeme_tutari_hesapla()

        return {
            "toplam_siparis_sayisi": toplam_siparis_sayisi,
            "toplam_iade_talebi": toplam_iade,
            "iade_orani_yuzde": iade_orani,
            "durum_dagilimi": durum_dagilimi,
            "tur_dagilimi": tur_dagilimi,
            "toplam_onaylanan_geri_odeme": round(toplam_onaylanan_geri_odeme, 2)
        }