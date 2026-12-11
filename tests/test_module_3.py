"""Kargo modülü için birim ve entegrasyon testleri.

Bu dosyayı modül dosyalarıyla (base.py, service.py vb.) aynı klasöre koyun.
Çalıştırmak için:  python test.py
Yalnızca standart kütüphane kullanılır.

"@unittest.expectedFailure" ile işaretli testler, koddaki bilinen hataları
gösterir. Hatayı düzelttiğinizde o işareti kaldırın.
"""
import contextlib
import importlib
import io
import os
import sys
import unittest

# Modül dosyaları göreli import kullandığı için klasörü paket olarak yüklüyoruz
KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(KLASOR))
PAKET = os.path.basename(KLASOR)

k = importlib.import_module(PAKET)
Gonderi = importlib.import_module(PAKET + ".base").Gonderi
demo = importlib.import_module(PAKET + ".demo")

GECERLI_TCKN = "10000000146"
GECERLI_VKN = "1234567890"


# ----------------------------------------------------------------------------
# Yardımcı fonksiyonlar: her testte uzun parametre listesi yazmamak için
# ----------------------------------------------------------------------------
def temel_veri(**degisiklikler):
    veri = {
        "takip_no": "TRK001",
        "siparis_no": "SIP001",
        "gonderici_tipi": "BIREYSEL",
        "kimlik_no": GECERLI_TCKN,
        "alici_ad": "Ahmet Yılmaz",
        "varis_ili": "Ankara",
        "agirlik_kg": 4.0,
        "en_cm": 20,
        "boy_cm": 20,
        "yukseklik_cm": 20,
        "beyan_degeri_tl": 800.0,
        "icerik_kategorisi": "kitap",
    }
    veri.update(degisiklikler)
    return veri


def standart(**d):
    # base.py parametre adı "icerik_kategorsi", alt sınıflarda "icerik_kategorisi"
    return k.StandartKargo(**temel_veri(**d))


def ekspres(**d):
    return k.EkspresKargo(**temel_veri(**d))


def kapida(**d):
    d.setdefault("tahsilat_tutari", 1200.0)
    return k.KapidaOdemeliKargo(**temel_veri(**d))


def soguk(**d):
    d.setdefault("sicaklik_c", 4.0)
    d.setdefault("termal_kutu_var", True)
    return k.SogukZincirKargo(**temel_veri(**d))


def kirilgan(**d):
    d.setdefault("ozel_ambalaj_var", True)
    return k.KirilganKargo(**temel_veri(**d))


class ServisTabani(unittest.TestCase):
    """Her test için boş bir depo ve servis hazırlar."""

    def setUp(self):
        self.repo = k.KargoRepository()
        self.servis = k.KargoServisi(self.repo)

    def kabul(self, gonderi):
        return self.servis.kargo_kabul_et(gonderi)


# ----------------------------------------------------------------------------
# 1. Gönderi oluşturma
# ----------------------------------------------------------------------------
class GonderiOlusturmaTestleri(unittest.TestCase):
    def test_metin_alanlari_duzenlenir(self):
        g = standart(takip_no="  trk55 ", siparis_no=" sip9 ",
                     alici_ad="  Ali Veli ", varis_ili=" ankara ",
                     icerik_kategorisi="  KITAP".replace("I", "i"))
        self.assertEqual(g.takip_no, "TRK55")
        self.assertEqual(g.siparis_no, "SIP9")
        self.assertEqual(g.alici_ad, "Ali Veli")
        self.assertEqual(g.varis_ili, "Ankara")
        self.assertEqual(g.icerik_kategorisi, "kitap")

    def test_baslangic_durumu_ve_hareket(self):
        g = standart()
        self.assertEqual(g.durum, "HAZIRLANIYOR")
        self.assertEqual(len(g.hareket_gecmisi()), 1)
        self.assertTrue(g.hareket_gecmisi()[0].startswith("1. Adım:"))

    def test_soyut_sinif_olusturulamaz(self):
        with self.assertRaises(TypeError):
            Gonderi(**temel_veri())

    def test_sayac_basarili_kayitta_artar(self):
        once = Gonderi.toplam_gonderi_sayisi()
        standart()
        ekspres()
        self.assertEqual(Gonderi.toplam_gonderi_sayisi(), once + 2)

    def test_sayac_hatali_kayitta_artmaz(self):
        once = Gonderi.toplam_gonderi_sayisi()
        with self.assertRaises(k.FizikselLimitHatasi):
            standart(agirlik_kg=50)
        self.assertEqual(Gonderi.toplam_gonderi_sayisi(), once)

    def test_hareket_gecmisi_kopya_dondurur(self):
        g = standart()
        liste = g.hareket_gecmisi()
        liste.append("sahte")
        self.assertEqual(len(g.hareket_gecmisi()), 1)


# ----------------------------------------------------------------------------
# 2. Kimlik, VKN ve irsaliye kontrolleri
# ----------------------------------------------------------------------------
class KimlikVeBelgeTestleri(unittest.TestCase):
    def test_gecerli_tckn(self):
        self.assertTrue(Gonderi.tckn_dogrula(GECERLI_TCKN))

    def test_gecersiz_tckn_ornekleri(self):
        ornekler = ["", "123", "00000000146", "1000000014A",
                    "10000000147", "10000000156", "100000001460"]
        for tckn in ornekler:
            with self.subTest(tckn=tckn):
                self.assertFalse(Gonderi.tckn_dogrula(tckn))

    def test_bireysel_hatali_tckn_reddedilir(self):
        with self.assertRaises(k.BelgeVeKimlikHatasi):
            standart(kimlik_no="12345678901")

    def test_kimlik_bosluklari_temizlenir(self):
        g = standart(kimlik_no=f"  {GECERLI_TCKN} ")
        self.assertEqual(g.kimlik_no, GECERLI_TCKN)

    def test_gecersiz_gonderici_tipi(self):
        with self.assertRaises(k.BelgeVeKimlikHatasi):
            standart(gonderici_tipi="DERNEK")

    def test_kurumsal_gecerli(self):
        g = standart(gonderici_tipi="kurumsal", kimlik_no=GECERLI_VKN,
                     irsaliye_no=" irs123 ")
        self.assertEqual(g.irsaliye_no, "IRS123")

    def test_kurumsal_hatali_vkn(self):
        for vkn in ["123456789", "12345678901", "12345ABCDE"]:
            with self.subTest(vkn=vkn), self.assertRaises(k.BelgeVeKimlikHatasi):
                standart(gonderici_tipi="KURUMSAL", kimlik_no=vkn,
                         irsaliye_no="IRS123")

    def test_kurumsal_irsaliye_zorunlu(self):
        for belge in [None, "", "12345", "  123  "]:
            with self.subTest(belge=belge), self.assertRaises(k.BelgeVeKimlikHatasi):
                standart(gonderici_tipi="KURUMSAL", kimlik_no=GECERLI_VKN,
                         irsaliye_no=belge)

    def test_bireysel_irsaliye_istege_bagli(self):
        self.assertIsNone(standart().irsaliye_no)


# ----------------------------------------------------------------------------
# 3. Fiziksel ve mali limitler
# ----------------------------------------------------------------------------
class LimitTestleri(unittest.TestCase):
    def test_desi_hesabi(self):
        self.assertEqual(Gonderi.desi_hesapla(20, 20, 20), 2.67)
        self.assertEqual(Gonderi.desi_hesapla(30, 30, 30), 9.0)

    def test_ucretlendirme_birimi_agirlik(self):
        self.assertEqual(standart(agirlik_kg=4).ucretlendirme_birimi, 4.0)

    def test_ucretlendirme_birimi_desi(self):
        g = standart(agirlik_kg=1, en_cm=30, boy_cm=30, yukseklik_cm=30)
        self.assertEqual(g.ucretlendirme_birimi, 9.0)

    def test_sinir_degerler_kabul_edilir(self):
        self.assertEqual(standart(agirlik_kg=30).agirlik_kg, 30.0)
        self.assertEqual(standart(en_cm=40, boy_cm=50, yukseklik_cm=60).desi, 40.0)
        self.assertEqual(standart(en_cm=120, boy_cm=10, yukseklik_cm=10).desi, 4.0)

    def test_sinir_asimlari_reddedilir(self):
        ornekler = [
            {"agirlik_kg": 30.01},
            {"en_cm": 40, "boy_cm": 50, "yukseklik_cm": 61},
            {"en_cm": 121, "boy_cm": 10, "yukseklik_cm": 10},
        ]
        for veri in ornekler:
            with self.subTest(veri=veri), self.assertRaises(k.FizikselLimitHatasi):
                standart(**veri)

    def test_sayisal_olmayan_olculer(self):
        for alan in ["agirlik_kg", "en_cm", "boy_cm", "yukseklik_cm"]:
            for deger in ["5", None, True]:
                with self.subTest(alan=alan, deger=deger):
                    with self.assertRaises(TypeError):
                        standart(**{alan: deger})

    def test_sifir_ve_negatif_olculer(self):
        for alan in ["agirlik_kg", "en_cm", "boy_cm", "yukseklik_cm"]:
            for deger in [0, -1]:
                with self.subTest(alan=alan, deger=deger):
                    with self.assertRaises(ValueError):
                        standart(**{alan: deger})

    def test_hatali_guncelleme_eski_olculeri_korur(self):
        g = standart()
        with self.assertRaises(k.FizikselLimitHatasi):
            g.olculeri_ayarla(45, 10, 10, 10)
        self.assertEqual(g.agirlik_kg, 4.0)
        self.assertEqual(g.desi, 2.67)

    def test_beyan_degeri_sinirlari(self):
        self.assertEqual(standart(beyan_degeri_tl=0).beyan_degeri_tl, 0)
        self.assertEqual(standart(beyan_degeri_tl=10000).beyan_degeri_tl, 10000)

    def test_negatif_beyan_degeri(self):
        with self.assertRaises(k.MaliLimitHatasi):
            standart(beyan_degeri_tl=-1)

    def test_fazla_beyan_degeri_hata_verir(self):
        with self.assertRaises(ValueError):
            standart(beyan_degeri_tl=10000.01)

    def test_yasakli_urunler(self):
        for urun in k.TasimaLimitleri.Yasakli_Urunler:
            with self.subTest(urun=urun), self.assertRaises(k.YasakliUrunHatasi):
                standart(icerik_kategorisi=urun)


# ----------------------------------------------------------------------------
# 4. Ücret, teslimat süresi ve kabul şartları (çok biçimlilik)
# ----------------------------------------------------------------------------
class KargoTuruTestleri(unittest.TestCase):
    def test_standart_ucret(self):
        self.assertAlmostEqual(standart().ucret_hesapla(), 79.0)

    def test_standart_subeden_teslim_indirimi(self):
        self.assertAlmostEqual(standart(subeden_teslim=True).ucret_hesapla(), 67.15)

    def test_kapida_odemeli_ucret(self):
        self.assertAlmostEqual(kapida(agirlik_kg=3).ucret_hesapla(), 112.0)

    def test_ekspres_ucret(self):
        g = ekspres(agirlik_kg=2, yukseklik_cm=15)
        self.assertAlmostEqual(g.ucret_hesapla(), 177.5)

    def test_ekspres_ozel_hiz_katsayisi(self):
        g = ekspres(agirlik_kg=2, yukseklik_cm=15, hiz_katsayisi=2)
        self.assertAlmostEqual(g.ucret_hesapla(), 284.0)

    def test_soguk_zincir_serin_ve_donmus_ucret(self):
        olcu = {"agirlik_kg": 6, "en_cm": 30, "boy_cm": 30, "yukseklik_cm": 25}
        self.assertAlmostEqual(soguk(**olcu).ucret_hesapla(), 280.0)
        for sicaklik in [0, -18]:
            with self.subTest(sicaklik=sicaklik):
                g = soguk(sicaklik_c=sicaklik, **olcu)
                self.assertAlmostEqual(g.ucret_hesapla(), 310.0)

    def test_kirilgan_ucret_sigorta_dahil(self):
        g = kirilgan(agirlik_kg=5, en_cm=30, boy_cm=30, yukseklik_cm=30,
                     beyan_degeri_tl=7500)
        self.assertAlmostEqual(g.ucret_hesapla(), 353.0)

    def test_teslimat_sureleri(self):
        beklenen = [(standart, 72), (kapida, 72), (ekspres, 24),
                    (soguk, 36), (kirilgan, 48)]
        for uretici, saat in beklenen:
            with self.subTest(tur=uretici.__name__):
                self.assertEqual(uretici().teslimat_suresi_saat(), saat)

    def test_uygun_gonderiler_kabul_sartini_gecer(self):
        for uretici in [standart, kapida, ekspres, soguk, kirilgan]:
            with self.subTest(tur=uretici.__name__):
                self.assertTrue(uretici().kabul_sartlarini_denetle())

    def test_feragat_gerektiren_icerik(self):
        for icerik in k.TasimaLimitleri.FERAGAT_GEREKTIRENLER:
            with self.subTest(icerik=icerik):
                g = standart(icerik_kategorisi=icerik)
                with self.assertRaises(k.KargoHatasi):
                    g.kabul_sartlarini_denetle()
                g.feragatname_onayla()
                self.assertTrue(g.kabul_sartlarini_denetle())

    def test_tur_bazli_ret_durumlari(self):
        hatalilar = [
            kapida(tahsilat_tutari=5000.01),
            ekspres(icerik_kategorisi="batarya"),
            soguk(termal_kutu_var=False),
            kirilgan(ozel_ambalaj_var=False),
        ]
        for g in hatalilar:
            with self.subTest(tur=type(g).__name__), self.assertRaises(k.KargoHatasi):
                g.kabul_sartlarini_denetle()

    def test_tahsilat_ust_siniri_dahildir(self):
        self.assertTrue(kapida(tahsilat_tutari=5000).kabul_sartlarini_denetle())


# ----------------------------------------------------------------------------
# 5. Durum geçişleri ve istisnalar
# ----------------------------------------------------------------------------
class DurumVeIstisnaTestleri(unittest.TestCase):
    def test_durum_buyuk_harfe_cevrilir(self):
        g = standart()
        g.durum_degistir(" dagitimda ".replace("i", "I"), "Yola çıktı")
        self.assertEqual(g.durum, "DAGITIMDA")
        self.assertIn("Yola çıktı", g.hareket_gecmisi()[-1])

    def test_gecersiz_durum(self):
        g = standart()
        with self.assertRaises(k.DurumGecisHatasi):
            g.durum_degistir("KAYBOLDU")
        self.assertEqual(g.durum, "HAZIRLANIYOR")

    def test_teslim_sonrasi_degisiklik_engellenir(self):
        g = standart()
        g.durum_degistir("TESLIM_EDILDI")
        with self.assertRaises(k.DurumGecisHatasi):
            g.durum_degistir("IADE")

    def test_istisna_alanlari(self):
        hata = k.KargoHatasi("Sorun", "TRK1")
        self.assertEqual((hata.mesaj, hata.takip_no), ("Sorun", "TRK1"))
        self.assertEqual(str(hata), "[TRK1] Sorun")
        self.assertIsInstance(hata, ValueError)

    def test_istisna_tip_kontrolu(self):
        with self.assertRaises(TypeError):
            k.KargoHatasi(5)
        with self.assertRaises(TypeError):
            k.KargoHatasi("mesaj", 5)


# ----------------------------------------------------------------------------
# 6. Depo (Repository)
# ----------------------------------------------------------------------------
class DepoTestleri(unittest.TestCase):
    def setUp(self):
        self.repo = k.KargoRepository()
        self.a = standart()
        self.b = ekspres(takip_no="TRK002", siparis_no="SIP002",
                         alici_ad="Zeynep Kaya", varis_ili="Çorum",
                         agirlik_kg=10, beyan_degeri_tl=6000,
                         icerik_kategorisi="giyim")
        self.repo.ekle(self.a)
        self.repo.ekle(self.b)

    def test_bul_ve_var_mi(self):
        self.assertIs(self.repo.bul(" trk001 "), self.a)
        self.assertTrue(self.repo.var_mi("trk002"))
        self.assertFalse(self.repo.var_mi("YOK"))

    def test_olmayan_kayit(self):
        with self.assertRaises(k.KayitBulunamadiHatasi):
            self.repo.bul("YOK")
        with self.assertRaises(k.KayitBulunamadiHatasi):
            self.repo.sil("YOK")

    def test_ayni_takip_no_eklenemez(self):
        with self.assertRaises(k.KargoHatasi):
            self.repo.ekle(standart())
        self.assertEqual(self.repo.kayit_sayisi(), 2)

    def test_filtreler(self):
        r = self.repo
        self.assertEqual(r.siparise_gore_getir("sip002"), [self.b])
        self.assertEqual(r.duruma_gore_getir("hazirlaniyor".replace("i", "I")),
                         [self.a, self.b])
        self.assertEqual(r.sehre_gore_getir("çorum"), [self.b])
        self.assertEqual(r.ture_gore_getir("EkspresKargo"), [self.b])
        self.assertEqual(r.kimlige_gore_getir(GECERLI_TCKN), [self.a, self.b])
        self.assertEqual(r.kategoriye_gore_getir(" giyim "), [self.b])
        self.assertEqual(r.alici_adina_gore_ara("zey"), [self.b])
        self.assertEqual(r.agirlik_araligina_gore_getir(4, 4), [self.a])
        self.assertEqual(r.yuksek_degerli_kargolari_getir(6000), [self.b])

    def test_sayimlar(self):
        self.assertEqual(self.repo.duruma_gore_say("HAZIRLANIYOR"), 2)
        self.assertEqual(self.repo.sehre_gore_say("ankara"), 1)

    def test_silme_ve_temizleme(self):
        self.repo.sil("trk001")
        self.assertEqual(self.repo.hepsini_getir(), [self.b])
        self.repo.tumunu_temizle()
        self.assertEqual(self.repo.kayit_sayisi(), 0)


# ----------------------------------------------------------------------------
# 7. Servis
# ----------------------------------------------------------------------------
class ServisTestleri(ServisTabani):
    def test_kargo_kabul(self):
        g = self.kabul(standart())
        self.assertEqual(g.durum, "SUBEDE_KABUL")
        self.assertTrue(self.repo.var_mi("TRK001"))

    def test_reddedilen_kargo_depoya_girmez(self):
        g = soguk(termal_kutu_var=False)
        with self.assertRaises(k.KargoHatasi):
            self.kabul(g)
        self.assertEqual(self.repo.kayit_sayisi(), 0)
        self.assertEqual(g.durum, "HAZIRLANIYOR")

    def test_bos_depo(self):
        self.assertEqual(self.servis.toplam_ucret_hesapla(), 0.0)
        self.assertEqual(self.servis.ortalama_teslimat_suresi(), 0.0)
        self.assertEqual(self.servis.genel_ozet_raporu()["toplam_kargo"], 0)

    def test_toplam_ucret_ve_ortalama_sure(self):
        a = self.kabul(standart())
        b = self.kabul(ekspres(takip_no="TRK002"))
        self.assertAlmostEqual(self.servis.toplam_ucret_hesapla(),
                               a.ucret_hesapla() + b.ucret_hesapla())
        self.assertEqual(self.servis.ortalama_teslimat_suresi(), 48.0)

    def test_durum_guncelle(self):
        self.kabul(standart())
        g = self.servis.durum_guncelle("trk001", "DAGITIMDA")
        self.assertEqual(g.durum, "DAGITIMDA")

    def test_kurye_zimmetle(self):
        self.kabul(standart())
        sonuc = self.servis.kurye_zimmetle(("TRK001",), " Murat ")
        self.assertEqual(sonuc[0].durum, "AKTARMADA")
        self.assertEqual(sonuc[0]._kurye_ad, "Murat")

    def test_kurye_hatali_girdi(self):
        for liste, ad in [("TRK001", "Murat"), ([], "  "), ([], None)]:
            with self.subTest(liste=liste, ad=ad), self.assertRaises(k.KargoHatasi):
                self.servis.kurye_zimmetle(liste, ad)

    def test_arac_kapasitesi(self):
        self.kabul(standart())
        self.kabul(standart(takip_no="TRK002"))
        liste = ["TRK001", "TRK002"]
        sonuc = self.servis.arac_kapasite_kontrol(liste, 8, 5.34)
        self.assertEqual(sonuc, {"uygun": True, "toplam_kg": 8.0,
                                 "toplam_desi": 5.34})
        self.assertFalse(self.servis.arac_kapasite_kontrol(liste, 7, 10)["uygun"])
        self.assertFalse(self.servis.arac_kapasite_kontrol(liste, 10, 5)["uygun"])

    def test_tazminat(self):
        self.kabul(standart(beyan_degeri_tl=800))
        self.kabul(standart(takip_no="TRK002", beyan_degeri_tl=7500))
        self.assertEqual(self.servis.tazminat_hesapla("TRK001", False), 800)
        self.assertEqual(self.servis.tazminat_hesapla("TRK002", False), 2500)
        self.assertEqual(self.servis.tazminat_hesapla("TRK002", True), 5000)

    def test_hasar_tutanagi(self):
        g = self.kabul(standart(beyan_degeri_tl=3000))
        sonuc = self.servis.hasar_tutanagi_ac("TRK001", "Kutu ezildi")
        self.assertEqual(sonuc, {"takip_no": "TRK001", "tazminat_tl": 2500})
        self.assertEqual(g.durum, "HASARLI")

    def test_teslim_edilene_hasar_acilamaz(self):
        self.kabul(standart())
        self.servis.durum_guncelle("TRK001", "TESLIM_EDILDI")
        with self.assertRaises(k.DurumGecisHatasi):
            self.servis.hasar_tutanagi_ac("TRK001", "Geç bildirim")

    def test_iade(self):
        self.kabul(standart())
        g = self.servis.iade_baslat("TRK001", "Adreste yok")
        self.assertEqual(g.durum, "IADE")

    def test_etiket(self):
        self.kabul(standart())
        self.assertEqual(self.servis.kargo_etiketi_yazdir("TRK001"),
                         "TAKIP: TRK001 | ALICI: Ahmet Yılmaz | UCRET: 79.0 TL")

    def test_genel_rapor(self):
        durumlar = ["TESLIM_EDILDI", "IADE", "HASARLI", "DAGITIMDA"]
        for sira, durum in enumerate(durumlar):
            no = f"TRK{sira}"
            self.kabul(standart(takip_no=no))
            self.servis.durum_guncelle(no, durum)
        rapor = self.servis.genel_ozet_raporu()
        self.assertEqual(rapor["toplam_kargo"], 4)
        for alan in ["teslim_edilen", "iade_edilen", "hasarli", "aktif_yolda"]:
            self.assertEqual(rapor[alan], 1, alan)
        self.assertAlmostEqual(rapor["toplam_gelir_tl"], 316.0)


# ----------------------------------------------------------------------------
# 8. Bilinen hatalar (düzeltince expectedFailure satırını silin)
# ----------------------------------------------------------------------------
class BilinenHataTestleri(ServisTabani):
    @unittest.expectedFailure
    def test_fazla_beyan_mali_limit_hatasi_olmali(self):
        with self.assertRaises(k.MaliLimitHatasi):
            standart(beyan_degeri_tl=20000)

    @unittest.expectedFailure
    def test_demo_hatasiz_calismali(self):
        with contextlib.redirect_stdout(io.StringIO()):
            demo.demo_calistir()

    @unittest.expectedFailure
    def test_sehir_aramasi_turkce_i_harfi(self):
        self.kabul(standart(varis_ili="İzmir"))
        self.assertEqual(self.repo.sehre_gore_say("izmir"), 1)

    @unittest.expectedFailure
    def test_ad_aramasi_turkce_i_harfi(self):
        self.kabul(standart(alici_ad="İlker Ak"))
        self.assertEqual(len(self.repo.alici_adina_gore_ara("ilker")), 1)

    @unittest.expectedFailure
    def test_negatif_tahsilat_reddedilmeli(self):
        with self.assertRaises(k.KargoHatasi):
            kapida(tahsilat_tutari=-100).kabul_sartlarini_denetle()

    @unittest.expectedFailure
    def test_toplu_zimmet_yarida_kalmamali(self):
        g = self.kabul(standart())
        with self.assertRaises(k.KayitBulunamadiHatasi):
            self.servis.kurye_zimmetle(["TRK001", "YOK"], "Murat")
        self.assertEqual(g.durum, "SUBEDE_KABUL")


if __name__ == "__main__":
    unittest.main(verbosity=2)
