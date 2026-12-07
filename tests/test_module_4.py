import unittest
from app.modules.module_4.base import TemelIadeTalebi
from app.modules.module_4.exceptions import (
    GecersizDurumGecisiHatasi,
    GecersizIadeVerisiHatasi,
    IadeBulunamadiHatasi,
    IadeSuresiAsimiHatasi,
    IadeUygunlukHatasi,
    MukerrerIadeHatasi,
)
from app.modules.module_4.implementations import (
    EksikUrunIadesi,
    GarantiKapsamiIadesi,
    HasarliUrunIadesi,
    MusteriTercihiIadesi,
    YanlisUrunIadesi,
)
from app.modules.module_4.repository import IadeDeposu
from app.modules.module_4.service import IadeServisi


# İade talebi oluşturma, durum geçişleri ve temel doğrulama testlerini içerir.
class TestIadeTalebiVeSurec(unittest.TestCase):

    # Her test öncesi temiz depo ve servis oluşturur.
    def setUp(self):
        self.depo = IadeDeposu()
        self.servis = IadeServisi(self.depo)

    # Geçerli bir iade talebinin başarıyla oluşturulduğunu doğrular.
    def test_iade_talebi_olusturma_basarili(self):
        talep = HasarliUrunIadesi("https://img.test/1.jpg", "orta", True, "IAD-1", "SIP-1", "MUS-1", 500.0, "Kutu hasarlı", 3)
        eklenen = self.servis.iade_talebi_olustur(talep)
        self.assertEqual(eklenen.durum, "TALEP_EDILDI")
        self.assertEqual(self.depo.toplam_kayit_sayisi(), 1)
        self.assertEqual(len(eklenen.durum_gecmisi), 1)

    # İnceleme ve onay aşamalarından geçen talebin durumunu doğrular.
    def test_inceleme_ve_onay_akisi(self):
        talep = YanlisUrunIadesi("Klavye", "Mouse", False, "IAD-2", "SIP-2", "MUS-1", 750.0, "Yanlış ürün", 2)
        self.servis.iade_talebi_olustur(talep)
        self.servis.talebi_incelemeye_al("IAD-2")
        self.assertEqual(talep.durum, "INCELENIYOR")
        self.servis.talebi_onayla("IAD-2")
        self.assertEqual(talep.durum, "ONAYLANDI")
        self.assertEqual(len(talep.durum_gecmisi), 3)

    # Reddedilen bir talebin tekrar onaylanamadığını doğrular.
    def test_reddedilen_iade_tekrar_onaylanamaz(self):
        talep = MusteriTercihiIadesi(False, False, 50.0, "IAD-3", "SIP-3", "MUS-2", 400.0, "Vazgeçtim", 4)
        self.servis.iade_talebi_olustur(talep)
        self.servis.talebi_reddet("IAD-3", "Ürün etiketi koparılmış.")
        self.assertEqual(talep.durum, "REDDEDILDI")
        self.assertEqual(talep.red_notu, "Ürün etiketi koparılmış.")
        with self.assertRaises(GecersizDurumGecisiHatasi):
            self.servis.talebi_onayla("IAD-3")

    # Aynı siparişe aktif talep varken ikinci talebin engellendiğini doğrular.
    def test_mukerrer_siparis_talebi_engellenir(self):
        ilk = YanlisUrunIadesi("A", "B", False, "IAD-4", "SIP-4", "MUS-2", 300.0, "Yanlış ürün", 1)
        ikinci = YanlisUrunIadesi("A", "C", False, "IAD-5", "SIP-4", "MUS-2", 300.0, "Tekrar talep", 2)
        self.servis.iade_talebi_olustur(ilk)
        with self.assertRaises(MukerrerIadeHatasi):
            self.servis.iade_talebi_olustur(ikinci)

    # Reddedilen sipariş için yeniden iade talebi açılabildiğini doğrular.
    def test_reddedilen_siparise_yeni_talep_acilabilir(self):
        ilk = MusteriTercihiIadesi(True, False, 40.0, "IAD-6", "SIP-6", "MUS-3", 250.0, "İlk deneme", 2)
        self.servis.iade_talebi_olustur(ilk)
        self.servis.talebi_reddet("IAD-6", "Ambalaj bozuk.")
        yeni = MusteriTercihiIadesi(False, False, 40.0, "IAD-7", "SIP-6", "MUS-3", 250.0, "İkinci deneme", 3)
        self.servis.iade_talebi_olustur(yeni)
        self.assertEqual(self.depo.toplam_kayit_sayisi(), 2)

    # Onaylanmış talebin iptal edilemediğini, bekleyenin iptal edildiğini doğrular.
    def test_talep_iptal_kurallari(self):
        t1 = EksikUrunIadesi(3, 2, "IAD-8", "SIP-8", "MUS-3", 600.0, "Eksik parça", 1)
        t2 = EksikUrunIadesi(2, 1, "IAD-9", "SIP-9", "MUS-3", 400.0, "Eksik parça", 2)
        self.servis.iade_talebi_olustur(t1)
        self.servis.iade_talebi_olustur(t2)
        self.servis.talebi_onayla("IAD-8")
        with self.assertRaises(IadeUygunlukHatasi):
            self.servis.talebi_iptal_et("IAD-8")
        self.assertTrue(self.servis.talebi_iptal_et("IAD-9"))
        self.assertIsNone(self.depo.id_ile_bul("IAD-9"))

    # Geçersiz veri girişlerinde GecersizIadeVerisiHatasi fırlatıldığını doğrular.
    def test_gecersiz_veri_dogrulamalari(self):
        with self.assertRaises(GecersizIadeVerisiHatasi):
            MusteriTercihiIadesi(False, False, 50.0, "", "SIP-10", "MUS-1", 100.0, "Sebep", 1)
        with self.assertRaises(GecersizIadeVerisiHatasi):
            MusteriTercihiIadesi(False, False, 50.0, "IAD-10", "SIP-10", "MUS-1", -100.0, "Sebep", 1)
        with self.assertRaises(GecersizIadeVerisiHatasi):
            HasarliUrunIadesi("https://img.test/a.jpg", "kritik", True, "IAD-11", "SIP-11", "MUS-1", 200.0, "Sebep", 1)
        with self.assertRaises(GecersizIadeVerisiHatasi):
            IadeServisi("gecersiz_depo")

    # Temel sınıftaki sınıf ve statik yardımcı metotları doğrular.
    def test_temel_sinif_yardimci_metotlari(self):
        self.assertIn("ONAYLANDI", TemelIadeTalebi.gecerli_durumlari_getir())
        self.assertTrue(TemelIadeTalebi.gecerli_tutar_mi(125.5))
        self.assertFalse(TemelIadeTalebi.gecerli_tutar_mi(True))
        self.assertFalse(TemelIadeTalebi.gecerli_tutar_mi(float("inf")))
        self.assertTrue(TemelIadeTalebi.gecerli_kimlik_mi("MUS-01"))
        self.assertFalse(TemelIadeTalebi.gecerli_kimlik_mi("   "))


# 14 günlük yasal iade süresi ve süre aşımı testlerini içerir.
class TestSuresiGecmisIade(unittest.TestCase):

    # Her test öncesi temiz depo ve servis oluşturur.
    def setUp(self):
        self.depo = IadeDeposu()
        self.servis = IadeServisi(self.depo)

    # 14. günde açılan talebin sınır değer olarak kabul edildiğini doğrular.
    def test_on_dorduncu_gun_sinir_degeri_kabul_edilir(self):
        talep = MusteriTercihiIadesi(False, False, 30.0, "IAD-20", "SIP-20", "MUS-1", 300.0, "Sınır günü", 14)
        self.servis.iade_talebi_olustur(talep)
        self.assertTrue(self.servis.iade_suresi_kontrol_et("IAD-20"))

    # 14 günü aşan taleplerde IadeSuresiAsimiHatasi fırlatıldığını doğrular.
    def test_on_besinci_gun_sure_asimi_hatasi_firlatir(self):
        gec_talep = MusteriTercihiIadesi(False, False, 30.0, "IAD-21", "SIP-21", "MUS-1", 300.0, "Geç talep", 15)
        with self.assertRaises(IadeSuresiAsimiHatasi) as ctx:
            self.servis.iade_talebi_olustur(gec_talep)
        self.assertEqual(ctx.exception.hata_kodu, "SURE_ASIMI")
        self.assertEqual(ctx.exception.gecen_gun, 15)

    # Süresi geçmiş nesnede uygunluk kontrolünün False döndüğünü doğrular.
    def test_suresi_gecmis_talebin_uygunlugu_false_doner(self):
        hasarli = HasarliUrunIadesi("https://img.test/2.jpg", "dusuk", False, "IAD-22", "SIP-22", "MUS-2", 450.0, "Hasarlı", 25)
        self.assertFalse(hasarli.uygunluk_dogrula())
        self.assertFalse(TemelIadeTalebi.iade_suresi_icinde_mi(25))
        self.assertFalse(TemelIadeTalebi.iade_suresi_icinde_mi(-1))
        self.assertFalse(TemelIadeTalebi.iade_suresi_icinde_mi(True))


# Alt sınıfların geri ödeme hesaplama ve uygunluk kurallarını test eder.
class TestGeriOdemeVeAltSiniflar(unittest.TestCase):

    # Hasarlı ürün iadesinin tam geri ödeme ve tutanak şartını doğrular.
    def test_hasarli_urun_geri_odeme_ve_uygunluk(self):
        tutanakli = HasarliUrunIadesi("https://img.test/h1.jpg", "yuksek", True, "IAD-30", "SIP-30", "MUS-1", 1200.0, "Kırık", 3)
        tutanaksiz = HasarliUrunIadesi("https://img.test/h2.jpg", "yuksek", False, "IAD-31", "SIP-31", "MUS-1", 1200.0, "Kırık", 3)
        self.assertEqual(tutanakli.geri_odeme_tutari_hesapla(), 1200.0)
        self.assertTrue(tutanakli.uygunluk_dogrula())
        self.assertFalse(tutanaksiz.uygunluk_dogrula())
        self.assertEqual(tutanakli.iade_turu_getir(), "HASARLI")

    # Yanlış ürün iadesinin geri ödeme ve paket açılma kuralını doğrular.
    def test_yanlis_urun_geri_odeme_ve_uygunluk(self):
        uygun = YanlisUrunIadesi("Kulaklık", "Hoparlör", False, "IAD-32", "SIP-32", "MUS-1", 800.0, "Yanlış ürün", 2)
        acilmis = YanlisUrunIadesi("Kulaklık", "Hoparlör", True, "IAD-33", "SIP-33", "MUS-1", 800.0, "Yanlış ürün", 2)
        ayni_urun = YanlisUrunIadesi("Kulaklık", "kulaklık", False, "IAD-34", "SIP-34", "MUS-1", 800.0, "Yanlış ürün", 2)
        self.assertEqual(uygun.geri_odeme_tutari_hesapla(), 800.0)
        self.assertTrue(uygun.uygunluk_dogrula())
        self.assertFalse(acilmis.uygunluk_dogrula())
        self.assertFalse(ayni_urun.uygunluk_dogrula())

    # Müşteri tercihi iadesinde kargo kesintisi ve hijyen kuralını doğrular.
    def test_musteri_tercihi_kesintili_geri_odeme(self):
        normal = MusteriTercihiIadesi(False, False, 75.0, "IAD-35", "SIP-35", "MUS-2", 500.0, "Beğenmedim", 4)
        yuksek_kesinti = MusteriTercihiIadesi(False, False, 600.0, "IAD-36", "SIP-36", "MUS-2", 500.0, "Beğenmedim", 4)
        hijyen = MusteriTercihiIadesi(False, True, 50.0, "IAD-37", "SIP-37", "MUS-2", 200.0, "Hijyen", 2)
        self.assertEqual(normal.geri_odeme_tutari_hesapla(), 425.0)
        self.assertEqual(yuksek_kesinti.geri_odeme_tutari_hesapla(), 0)
        self.assertTrue(normal.uygunluk_dogrula())
        self.assertFalse(hijyen.uygunluk_dogrula())

    # Eksik ürün iadesinde eksik adet oranına göre geri ödemeyi doğrular.
    def test_eksik_urun_oransal_geri_odeme(self):
        eksik = EksikUrunIadesi(4, 3, "IAD-38", "SIP-38", "MUS-3", 1000.0, "1 adet eksik", 1)
        self.assertEqual(eksik.eksik_adet, 1)
        self.assertEqual(eksik.geri_odeme_tutari_hesapla(), 250.0)
        self.assertTrue(eksik.uygunluk_dogrula())
        with self.assertRaises(GecersizIadeVerisiHatasi):
            EksikUrunIadesi(3, 3, "IAD-39", "SIP-39", "MUS-3", 300.0, "Hatalı adet", 1)

    # Garanti kapsamı iadesinde servis raporu ve kalan gün hesabını doğrular.
    def test_garanti_kapsami_geri_odeme_ve_kalan_gun(self):
        raporlu = GarantiKapsamiIadesi("Ekran yanığı", True, 12, "IAD-40", "SIP-40", "MUS-4", 2400.0, "Arıza", 10)
        raporsuz = GarantiKapsamiIadesi("Ekran yanığı", False, 12, "IAD-41", "SIP-41", "MUS-4", 2400.0, "Arıza", 10)
        self.assertEqual(raporlu.kalan_garanti_gunu(), 350)
        self.assertEqual(raporlu.geri_odeme_tutari_hesapla(), 2400.0)
        self.assertEqual(raporsuz.geri_odeme_tutari_hesapla(), 0.0)
        self.assertIn("kalan_garanti_gunu", raporlu.sozluge_cevir())

    # Farklı alt sınıfların tek listede çok biçimli hesaplandığını doğrular.
    def test_cok_bicimli_toplam_geri_odeme_hesabi(self):
        talepler = [
            HasarliUrunIadesi("https://img.test/p.jpg", "dusuk", False, "IAD-42", "SIP-42", "MUS-1", 1000.0, "Hasar", 2),
            MusteriTercihiIadesi(False, False, 100.0, "IAD-43", "SIP-43", "MUS-1", 600.0, "Tercih", 3),
            EksikUrunIadesi(5, 3, "IAD-44", "SIP-44", "MUS-1", 500.0, "Eksik", 1),
        ]
        toplam = sum(t.geri_odeme_tutari_hesapla() for t in talepler)
        self.assertEqual(toplam, 1700.0)


# IadeDeposu CRUD, filtreleme ve IadeServisi raporlama testlerini içerir.
class TestIadeDeposuVeServisRaporlama(unittest.TestCase):

    # Her test öncesi örnek kayıtlarla dolu depo ve servis hazırlar.
    def setUp(self):
        self.depo = IadeDeposu()
        self.servis = IadeServisi(self.depo)
        self.t1 = HasarliUrunIadesi("https://img.test/r1.jpg", "orta", True, "IAD-50", "SIP-50", "MUS-1", 1000.0, "Kutu ezik", 2)
        self.t2 = MusteriTercihiIadesi(False, False, 50.0, "IAD-51", "SIP-51", "MUS-1", 500.0, "Bedeni uymadı", 5)
        self.t3 = EksikUrunIadesi(2, 1, "IAD-52", "SIP-52", "MUS-2", 400.0, "Kutu ezik", 3)
        self.servis.iade_talebi_olustur(self.t1)
        self.servis.iade_talebi_olustur(self.t2)
        self.servis.iade_talebi_olustur(self.t3)

    # Depo ekleme, bulma, silme ve güncelleme işlemlerini doğrular.
    def test_depo_crud_islemleri(self):
        self.assertTrue(self.depo.var_mi("IAD-50"))
        self.assertEqual(self.depo.id_ile_bul("IAD-50"), self.t1)
        self.assertTrue(self.depo.sil("IAD-52"))
        self.assertFalse(self.depo.sil("OLMAYAN"))
        with self.assertRaises(IadeBulunamadiHatasi):
            self.depo.guncelle(self.t3)
        with self.assertRaises(MukerrerIadeHatasi):
            self.depo.ekle(self.t1)

    # Depo filtreleme metotlarının doğru kayıtları döndürdüğünü doğrular.
    def test_depo_filtreleme_metotlari(self):
        self.servis.talebi_onayla("IAD-50")
        self.assertEqual(len(self.depo.siparise_gore_filtrele("SIP-50")), 1)
        self.assertEqual(len(self.depo.duruma_gore_filtrele("ONAYLANDI")), 1)
        self.assertEqual(len(self.depo.musteriye_gore_filtrele("MUS-1")), 2)
        self.assertEqual(len(self.depo.ture_gore_filtrele("HASARLI")), 1)
        self.assertEqual(len(self.depo.tutara_gore_filtrele(500)), 2)
        gelismis = self.depo.gelismis_filtrele(musteri_id="MUS-1", durum="ONAYLANDI", tutar=800)
        self.assertEqual(len(gelismis), 1)

    # Depo dağılım, sözlük dönüşümü, geçmiş ve temizleme işlemlerini doğrular.
    def test_depo_dagilim_gecmis_ve_temizle(self):
        self.assertEqual(self.depo.durum_dagilimi()["TALEP_EDILDI"], 3)
        self.assertEqual(self.depo.tur_dagilimi()["HASARLI"], 1)
        self.assertEqual(len(self.depo.tumunu_sozluge_cevir()), 3)
        self.assertGreaterEqual(len(self.depo.islem_gecmisini_getir()), 3)
        self.depo.temizle()
        self.assertEqual(self.depo.toplam_kayit_sayisi(), 0)

    # Servisin sebep arama, sayım, müşteri özeti ve oran raporunu doğrular.
    def test_servis_raporlama_ve_sayim_metotlari(self):
        self.servis.talebi_onayla("IAD-50")
        self.servis.talebi_onayla("IAD-51")
        self.assertEqual(len(self.servis.nedene_gore_listele("ezik")), 2)
        self.assertEqual(self.servis.nedene_gore_sayim_yap(), {"kutu ezik": 2, "bedeni uymadı": 1})
        self.assertEqual(self.servis.ture_gore_geri_odeme_hesapla("IAD-51"), 450.0)
        ozet = self.servis.musteri_ozeti_getir("MUS-1")
        self.assertEqual(ozet["onaylanan_talep"], 2)
        self.assertEqual(ozet["toplam_geri_odeme"], 1450.0)
        rapor = self.servis.iade_orani_raporu_uret(30)
        self.assertEqual(rapor["iade_orani_yuzde"], 10.0)
        self.assertEqual(rapor["toplam_onaylanan_geri_odeme"], 1450.0)


if __name__ == "__main__":
    unittest.main()