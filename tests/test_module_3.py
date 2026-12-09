import unittest
from kargo_modulu.base import Gonderi
from kargo_modulu.constants import TasimaLimitleri
from kargo_modulu.exceptions import (
    DurumGecisHatasi,
    FizikselLimitHatasi,
    KargoHatasi,
    KayitBulunamadiHatasi,
    KimlikBelgeHatasi,
    MaliLimitHatasi,
    PaketlemeHatasi,
    YasakliUrunHatasi,
)
from kargo_modulu.implementations import (
    AyniGunKuryeKargo,
    EkspresKargo,
    KapidaOdemeliKargo,
    KirilganKargo,
    SogukZincirKargo,
    StandartKargo,
)
from kargo_modulu.repository import KargoRepository
from kargo_modulu.service import KargoServisi


class TestSabitlerVeBaseSinif(unittest.TestCase):
    def test_sabit_limitler(self):
        self.assertEqual(TasimaLimitleri.MAKS_AGIRLIK_KG, 30.0)
        self.assertEqual(TasimaLimitleri.MAKS_DESI, 40.0)
        self.assertEqual(TasimaLimitleri.MAKS_UZUNLUK_CM, 120.0)
        self.assertEqual(TasimaLimitleri.MAKS_KOLI_DEGERI_TL, 10000.0)

    def test_sabit_degistirme_engeli(self):
        sabit = TasimaLimitleri()
        with self.assertRaises(AttributeError):
            sabit.MAKS_DESI = 60.0

    def test_soyut_sinif_nesne_uretemez(self):
        with self.assertRaises(TypeError):
            Gonderi(
                "TRK01", "SIP01", "BIREYSEL", "10000000146",
                "Ali", "Ankara", 2.0, 10, 10, 10, 200.0, "kitap"
            )

    def test_desi_ve_tckn_statik_metotlar(self):
        self.assertEqual(Gonderi.desi_hesapla(30, 40, 25), 10.0)
        self.assertTrue(Gonderi.tckn_dogrula("10000000146"))
        self.assertFalse(Gonderi.tckn_dogrula("12345678901"))
        self.assertFalse(Gonderi.tckn_dogrula("01234567890"))

    def test_agirlik_desi_uzunluk_limitleri(self):
        with self.assertRaises(FizikselLimitHatasi):
            StandartKargo(
                "TRK02", "SIP02", "BIREYSEL", "10000000146",
                "Ali", "Ankara", 31.0, 10, 10, 10, 200.0, "kitap"
            )
        with self.assertRaises(FizikselLimitHatasi):
            StandartKargo(
                "TRK03", "SIP03", "BIREYSEL", "10000000146",
                "Ali", "Ankara", 5.0, 50, 50, 50, 200.0, "kitap"
            )
        with self.assertRaises(FizikselLimitHatasi):
            StandartKargo(
                "TRK04", "SIP04", "BIREYSEL", "10000000146",
                "Ali", "Ankara", 5.0, 125, 10, 10, 200.0, "kitap"
            )

    def test_sifir_ve_negatif_olcu_hatasi(self):
        with self.assertRaises(ValueError):
            StandartKargo(
                "TRK05", "SIP05", "BIREYSEL", "10000000146",
                "Ali", "Ankara", 0, 10, 10, 10, 200.0, "kitap"
            )

    def test_mali_limit_ve_yasakli_urun(self):
        with self.assertRaises(MaliLimitHatasi):
            StandartKargo(
                "TRK06", "SIP06", "BIREYSEL", "10000000146",
                "Ali", "Ankara", 2.0, 10, 10, 10, 12000.0, "kitap"
            )
        with self.assertRaises(YasakliUrunHatasi):
            StandartKargo(
                "TRK07", "SIP07", "BIREYSEL", "10000000146",
                "Ali", "Ankara", 2.0, 10, 10, 10, 200.0, "patlayici"
            )

    def test_kimlik_ve_irsaliye_dogrulama(self):
        with self.assertRaises(KimlikBelgeHatasi):
            StandartKargo(
                "TRK08", "SIP08", "BIREYSEL", "11111111111",
                "Ali", "Ankara", 2.0, 10, 10, 10, 200.0, "kitap"
            )
        with self.assertRaises(KimlikBelgeHatasi):
            StandartKargo(
                "TRK09", "SIP09", "KURUMSAL", "12345",
                "Firma", "Ankara", 2.0, 10, 10, 10, 200.0, "kitap", irsaliye_no="IRS12345"
            )
        with self.assertRaises(KimlikBelgeHatasi):
            StandartKargo(
                "TRK10", "SIP10", "KURUMSAL", "1234567890",
                "Firma", "Ankara", 2.0, 10, 10, 10, 200.0, "kitap", irsaliye_no=None
            )

    def test_alici_ve_sehir_kapsulleme(self):
        with self.assertRaises(ValueError):
            StandartKargo(
                "TRK11", "SIP11", "BIREYSEL", "10000000146",
                "Al", "Ankara", 2.0, 10, 10, 10, 200.0, "kitap"
            )
        with self.assertRaises(ValueError):
            StandartKargo(
                "TRK12", "SIP12", "BIREYSEL", "10000000146",
                "Ali", "A", 2.0, 10, 10, 10, 200.0, "kitap"
            )


class TestAltiAltSinif(unittest.TestCase):
    def test_standart_kargo(self):
        k1 = StandartKargo(
            "TRK20", "SIP20", "BIREYSEL", "10000000146",
            "Veli", "Bursa", 10.0, 10, 10, 10, 500.0, "kitap", subeden_teslim=True
        )
        self.assertEqual(k1.ucret_hesapla(), 110.5)
        self.assertEqual(k1.teslimat_suresi_saat(), 72)

        k2 = StandartKargo(
            "TRK21", "SIP21", "BIREYSEL", "10000000146",
            "Veli", "Bursa", 2.0, 10, 10, 10, 300.0, "ambalajsiz_cam"
        )
        with self.assertRaises(PaketlemeHatasi):
            k2.kabul_sartlarini_denetle()
        k2.feragatname_onayla()
        self.assertTrue(k2.kabul_sartlarini_denetle())

    def test_ekspres_kargo(self):
        k1 = EkspresKargo(
            "TRK22", "SIP22", "BIREYSEL", "10000000146",
            "Ayşe", "İzmir", 5.0, 10, 10, 10, 1000.0, "evrak"
        )
        self.assertEqual(k1.ucret_hesapla(), 237.5)
        self.assertEqual(k1.teslimat_suresi_saat(), 24)

        k2 = EkspresKargo(
            "TRK23", "SIP23", "BIREYSEL", "10000000146",
            "Ayşe", "İzmir", 2.0, 10, 10, 10, 1000.0, "batarya"
        )
        with self.assertRaises(PaketlemeHatasi):
            k2.kabul_sartlarini_denetle()

    def test_soguk_zincir_kargo(self):
        k1 = SogukZincirKargo(
            "TRK24", "SIP24", "KURUMSAL", "1234567890",
            "Eczane", "Ankara", 5.0, 20, 20, 20, 2000.0, "ilac",
            sicaklik_c=-10.0, termal_kutu_var=True, irsaliye_no="IRS112233"
        )
        self.assertEqual(k1.ucret_hesapla(), 275.0)
        self.assertTrue(k1.kabul_sartlarini_denetle())

        k2 = SogukZincirKargo(
            "TRK25", "SIP25", "KURUMSAL", "1234567890",
            "Eczane", "Ankara", 5.0, 20, 20, 20, 2000.0, "ilac",
            sicaklik_c=30.0, termal_kutu_var=True, irsaliye_no="IRS112234"
        )
        with self.assertRaises(PaketlemeHatasi):
            k2.kabul_sartlarini_denetle()

    def test_kirilgan_kargo(self):
        k1 = KirilganKargo(
            "TRK26", "SIP26", "BIREYSEL", "10000000146",
            "Mert", "Antalya", 5.0, 20, 20, 20, 5000.0, "cam", ozel_ambalaj_var=True
        )
        self.assertEqual(k1.ucret_hesapla(), 255.0)

        k2 = KirilganKargo(
            "TRK27", "SIP27", "BIREYSEL", "10000000146",
            "Mert", "Antalya", 5.0, 20, 20, 20, 5000.0, "cam", ozel_ambalaj_var=False
        )
        with self.assertRaises(PaketlemeHatasi):
            k2.kabul_sartlarini_denetle()

    def test_kapida_odemeli_kargo(self):
        k1 = KapidaOdemeliKargo(
            "TRK28", "SIP28", "BIREYSEL", "10000000146",
            "Can", "Çorum", 4.0, 20, 20, 20, 1000.0, "saat",
            tahsilat_tutari=1000.0, odeme_turu="NAKIT"
        )
        self.assertEqual(k1.ucret_hesapla(), 121.0)
        self.assertTrue(k1.kabul_sartlarini_denetle())

        k2 = KapidaOdemeliKargo(
            "TRK29", "SIP29", "BIREYSEL", "10000000146",
            "Can", "Çorum", 4.0, 20, 20, 20, 1000.0, "saat",
            tahsilat_tutari=7000.0
        )
        with self.assertRaises(KargoHatasi):
            k2.kabul_sartlarini_denetle()

    def test_ayni_gun_kurye_kargo(self):
        k1 = AyniGunKuryeKargo(
            "TRK30", "SIP30", "BIREYSEL", "10000000146",
            "Ece", "Çorum", 3.0, 15, 15, 10, 500.0, "hediye",
            cikis_ili="Çorum", aksam_teslimat=True
        )
        self.assertEqual(k1.ucret_hesapla(), 215.0)
        self.assertEqual(k1.teslimat_suresi_saat(), 6)

        k2 = AyniGunKuryeKargo(
            "TRK31", "SIP31", "BIREYSEL", "10000000146",
            "Ece", "Ankara", 3.0, 15, 15, 10, 500.0, "hediye",
            cikis_ili="Çorum"
        )
        with self.assertRaises(KargoHatasi):
            k2.kabul_sartlarini_denetle()


class TestRepositoryVeServis(unittest.TestCase):
    def setUp(self):
        self.repo = KargoRepository()
        self.servis = KargoServisi(self.repo)
        self.k1 = StandartKargo(
            "TRK50", "SIP50", "BIREYSEL", "10000000146",
            "Ali", "Ankara", 4.0, 10, 10, 10, 1200.0, "kitap"
        )
        self.k2 = EkspresKargo(
            "TRK51", "SIP51", "BIREYSEL", "10000000146",
            "Veli", "Antalya", 2.0, 10, 10, 10, 8000.0, "saat"
        )

    def test_repo_filtreleme_ve_silme(self):
        self.servis.kargo_kabul_et(self.k1)
        self.servis.kargo_kabul_et(self.k2)
        self.assertEqual(self.repo.kayit_sayisi(), 2)
        self.assertEqual(len(self.repo.sehre_gore_getir("ankara")), 1)
        self.assertEqual(len(self.repo.siparise_gore_getir("SIP50")), 1)
        self.assertEqual(len(self.repo.ture_gore_getir("EkspresKargo")), 1)

        self.repo.sil("TRK50")
        with self.assertRaises(KayitBulunamadiHatasi):
            self.repo.bul("TRK50")

    def test_durum_gecisi_ve_teslim_kilidi(self):
        self.servis.kargo_kabul_et(self.k1)
        self.servis.durum_guncelle("TRK50", "TESLIM_EDILDI")
        with self.assertRaises(DurumGecisHatasi):
            self.servis.durum_guncelle("TRK50", "IADE")

    def test_kurye_zimmet_ve_kapasite(self):
        self.servis.kargo_kabul_et(self.k1)
        self.servis.kargo_kabul_et(self.k2)
        kapasite = self.servis.arac_kapasite_kontrol(["TRK50", "TRK51"], 20.0, 20.0)
        self.assertTrue(kapasite["uygun"])

        zimmet = self.servis.kurye_zimmetle(["TRK50", "TRK51"], "Hasan Usta")
        self.assertEqual(zimmet["adet"], 2)
        self.assertEqual(self.repo.bul("TRK50").durum, "DAGITIMDA")

    def test_tazminat_hasar_iade_ve_rapor(self):
        self.servis.kargo_kabul_et(self.k1)
        self.servis.kargo_kabul_et(self.k2)

        self.assertEqual(self.servis.tazminat_hesapla("TRK50", kayip_mi=False), 1200.0)
        self.assertEqual(self.servis.tazminat_hesapla("TRK51", kayip_mi=False), 2500.0)
        self.assertEqual(self.servis.tazminat_hesapla("TRK51", kayip_mi=True), 5000.0)

        tutanak = self.servis.hasar_tutanagi_ac("TRK51", "Kutu ezik")
        self.assertEqual(tutanak["tazminat_tl"], 2500.0)

        self.servis.iade_baslat("TRK50", "Alıcı adreste yok")
        rapor = self.servis.genel_ozet_raporu()
        self.assertEqual(rapor["toplam_kargo"], 2)
        self.assertEqual(rapor["hasarli"], 1)
        self.assertEqual(rapor["iade_edilen"], 1)


if __name__ == "__main__":
    unittest.main()
