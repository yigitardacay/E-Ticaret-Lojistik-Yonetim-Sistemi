from .constants import TasimaLimitleri


class KargoServisi:
    def __init__(self, repository):
        self._repo = repository

    def kargo_kabul_et(self, gonderi):
        # Çok Biçimlilik 1: Kargo türüne göre kendi kabul kuralı çalışır
        gonderi.kabul_sartlarini_denetle()
        gonderi.durum_degistir("SUBEDE_KABUL", "Kabul kontrolleri tamamlandı.")
        self._repo.ekle(gonderi)
        return gonderi

    def toplam_ucret_hesapla(self):
        # Çok Biçimlilik 2: Her kargo alt sınıfı kendi ucret_hesapla metodunu çalıştırır
        toplam = 0.0
        for gonderi in self._repo.hepsini_getir():
            toplam += gonderi.ucret_hesapla()
        return round(toplam, 2)

    def durum_guncelle(self, takip_no, yeni_durum, aciklama=""):
        gonderi = self._repo.bul(takip_no)
        gonderi.durum_degistir(yeni_durum, aciklama)
        return gonderi

    def tazminat_hesapla(self, takip_no, kayip_mi):
        gonderi = self._repo.bul(takip_no)
        if kayip_mi:
            ust_limit = TasimaLimitleri.AZAMI_KAYIP_TAZMINAT_TL
        else:
            ust_limit = TasimaLimitleri.AZAMI_HASAR_TAZMINAT_TL

        if gonderi.beyan_degeri_tl < ust_limit:
            return gonderi.beyan_degeri_tl
        return ust_limit