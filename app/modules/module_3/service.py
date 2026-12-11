from .constants import TasimaLimitleri
from .exceptions import DurumGecisHatasi, KargoHatasi


class KargoServisi:
    def __init__(self, repository):
        self._repo = repository

    def kargo_kabul_et(self, gonderi):
        # Ã‡ok BiÃ§imlilik 1: Her alt sÄ±nÄ±f kendi kabul ÅŸartÄ±nÄ± kontrol eder
        gonderi.kabul_sartlarini_denetle()
        gonderi.durum_degistir("SUBEDE_KABUL", "Åube kabulÃ¼ yapÄ±ldÄ±.")
        self._repo.ekle(gonderi)
        return gonderi

    def toplam_ucret_hesapla(self):
        # Ã‡ok BiÃ§imlilik 2: Her alt sÄ±nÄ±f kendi ucret_hesapla metodunu Ã§alÄ±ÅŸtÄ±rÄ±r
        toplam = 0.0
        tum_kargolar = self._repo.hepsini_getir()
        for gonderi in tum_kargolar:
            toplam = toplam + gonderi.ucret_hesapla()
        return round(toplam, 2)

    def ortalama_teslimat_suresi(self):
        # Ã‡ok BiÃ§imlilik 3: Her alt sÄ±nÄ±f kendi teslimat_suresi_saat deÄŸerini dÃ¶ner
        tum_kargolar = self._repo.hepsini_getir()
        if len(tum_kargolar) == 0:
            return 0.0

        toplam_saat = 0
        for gonderi in tum_kargolar:
            toplam_saat = toplam_saat + gonderi.teslimat_suresi_saat()
        ortalama = toplam_saat / len(tum_kargolar)
        return round(ortalama, 2)

    def durum_guncelle(self, takip_no, yeni_durum, aciklama=""):
        gonderi = self._repo.bul(takip_no)
        gonderi.durum_degistir(yeni_durum, aciklama)
        return gonderi

    def toplu_durum_guncelle(self, takip_no_listesi, yeni_durum, aciklama=""):
        if not isinstance(takip_no_listesi, (list, tuple)) or len(takip_no_listesi) == 0:
            raise KargoHatasi("Takip numaralarÄ± boÅŸ olmayan liste veya demet olmalÄ±dÄ±r.")

        guncellenenler = []
        for takip_no in takip_no_listesi:
            gonderi = self.durum_guncelle(takip_no, yeni_durum, aciklama)
            guncellenenler.append(gonderi)
        return guncellenenler

    def kurye_zimmetle(self, takip_no_listesi, kurye_ad):
        if not isinstance(takip_no_listesi, (list, tuple)):
            raise KargoHatasi("Takip numaralarÄ± liste veya demet olmalÄ±dÄ±r.")
        if not isinstance(kurye_ad, str) or not kurye_ad.strip():
            raise KargoHatasi("Kurye adÄ± boÅŸ olamaz.")

        zimmetlenen = []
        for takip_no in takip_no_listesi:
            gonderi = self._repo.bul(takip_no)
            gonderi._kurye_ad = kurye_ad.strip()
            gonderi.durum_degistir("AKTARMADA", f"{kurye_ad.strip()} kuryesine zimmetlendi")
            zimmetlenen.append(gonderi)
        return zimmetlenen

    def arac_kapasite_kontrol(self, takip_no_listesi, maks_kg, maks_desi):
        toplam_kg = 0.0
        toplam_desi = 0.0
        for takip_no in takip_no_listesi:
            gonderi = self._repo.bul(takip_no)
            toplam_kg = toplam_kg + gonderi.agirlik_kg
            toplam_desi = toplam_desi + gonderi.desi

        uygun_mu = toplam_kg <= maks_kg and toplam_desi <= maks_desi
        return {
            "uygun": uygun_mu,
            "toplam_kg": round(toplam_kg, 2),
            "toplam_desi": round(toplam_desi, 2),
        }

    def tazminat_hesapla(self, takip_no, kayip_mi):
        gonderi = self._repo.bul(takip_no)
        if kayip_mi:
            ust_limit = TasimaLimitleri.AZAMI_KAYIP_TAZMINAT_TL
        else:
            ust_limit = TasimaLimitleri.AZAMI_HASAR_TAZMINAT_TL

        if gonderi.beyan_degeri_tl < ust_limit:
            return gonderi.beyan_degeri_tl
        return ust_limit

    def hasar_tutanagi_ac(self, takip_no, aciklama):
        gonderi = self._repo.bul(takip_no)
        if gonderi.durum == "TESLIM_EDILDI":
            raise DurumGecisHatasi("Teslim edilmiÅŸ kargoya hasar tutanaÄŸÄ± aÃ§Ä±lamaz.", takip_no)

        gonderi.durum_degistir("HASARLI", aciklama)
        odenecek_tutar = self.tazminat_hesapla(takip_no, False)
        return {
            "takip_no": takip_no,
            "tazminat_tl": odenecek_tutar,
        }

    def iade_baslat(self, takip_no, neden):
        gonderi = self._repo.bul(takip_no)
        gonderi.durum_degistir("IADE", neden)
        return gonderi

    def kargo_etiketi_yazdir(self, takip_no):
        gonderi = self._repo.bul(takip_no)
        etiket = f"TAKIP: {gonderi.takip_no} | ALICI: {gonderi.alici_ad} | UCRET: {gonderi.ucret_hesapla()} TL"
        return etiket

    def sehre_gore_dagilim_raporu(self):
        dagilim = {}
        for gonderi in self._repo.hepsini_getir():
            sehir = gonderi.varis_ili
            dagilim[sehir] = dagilim.get(sehir, 0) + 1
        return dagilim

    def yuksek_riskli_gonderiler_raporu(self, esik_tl=2500.0):
        riskli_liste = self._repo.yuksek_degerli_kargolari_getir(esik_tl)
        toplam_beyan = sum(g.beyan_degeri_tl for g in riskli_liste)
        return {
            "esik_tl": esik_tl,
            "adet": len(riskli_liste),
            "toplam_beyan_tl": round(toplam_beyan, 2),
            "takip_nolari": [g.takip_no for g in riskli_liste],
        }

    def genel_ozet_raporu(self):
        tum_kargolar = self._repo.hepsini_getir()
        teslim = 0
        iade = 0
        hasarli = 0
        aktif = 0

        for gonderi in tum_kargolar:
            if gonderi.durum == "TESLIM_EDILDI":
                teslim = teslim + 1
            elif gonderi.durum == "IADE":
                iade = iade + 1
            elif gonderi.durum == "HASARLI":
                hasarli = hasarli + 1
            else:
                aktif = aktif + 1

        return {
            "toplam_kargo": len(tum_kargolar),
            "teslim_edilen": teslim,
            "aktif_yolda": aktif,
            "iade_edilen": iade,
            "hasarli": hasarli,
            "toplam_gelir_tl": self.toplam_ucret_hesapla(),
        }





