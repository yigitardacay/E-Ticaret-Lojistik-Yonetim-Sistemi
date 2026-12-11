import json
import os
import tempfile
import unittest
from datetime import date, datetime
from app.modules.module_2 import (BellekStokArayuzu,FonksiyonStokArayuzu,HizliSiparis,JsonSiparisVeriDeposu,KurumsalSiparis,SiparisKalemi,SiparisServisi,
    SiparisTaban,SiparisVeriDeposu,StandartSiparis,StokArayuzuTaban,)
# Testlerde kullanılan varsayılan ürün satırları
VARSAYILAN_URUNLER = [("A1", "Kalem", 10, 2), ("B2", "Defter", 25, 1)]
# Servis testlerinde kullanılan ham ürün verileri
URUN_SATIRLARI = [{"stok_kodu": "A1", "ad": "Kalem", "birim_fiyat": 10, "adet": 2},{"stok_kodu": "B2", "ad": "Defter", "birim_fiyat": 25, "adet": 1},]
# Stok arayüzü testlerinde kullanılan başlangıç stokları
BASLANGIC_STOKU = {"A1": 10, "B2": 5}
# Test verisini üreten yardımcı fonksiyon
def urunleri_uret(satirlar=None):
    satirlar = satirlar if satirlar is not None else VARSAYILAN_URUNLER
    return [SiparisKalemi(stok_kodu, ad, fiyat, adet) for stok_kodu, ad, fiyat, adet in satirlar]
# Standart sipariş üreten yardımcı fonksiyon
def standart_siparis_uret(siparis_no="SIP-00001", musteri="Ali Veli", **secenekler):
    return StandartSiparis(siparis_no, musteri, urunleri_uret(), **secenekler)
# Hızlı sipariş üreten yardımcı fonksiyon
def hizli_siparis_uret(siparis_no="SIP-00002", musteri="Ayşe Yılmaz", **secenekler):
    return HizliSiparis(siparis_no, musteri, urunleri_uret(), **secenekler)
# Kurumsal sipariş üreten yardımcı fonksiyon
def kurumsal_siparis_uret(siparis_no="SIP-00003", musteri="Mehmet Kaya", **secenekler):
    secenekler.setdefault("sirket_adi", "Hitit A.Ş.")
    return KurumsalSiparis(siparis_no, musteri, urunleri_uret(), **secenekler)
# SiparisKalemi sınıfı testleri
class SiparisKalemiTestleri(unittest.TestCase):
    # Geçerli ürün satırı oluşturulur
    def test_gecerli_kalem_olusturulur(self):
        kalem = SiparisKalemi(" A1 ", " Kalem ", 10, 3)
        self.assertEqual(kalem.stok_kodu, "A1")
        self.assertEqual(kalem.ad, "Kalem")
        self.assertEqual(kalem.satir_toplami, 30.0)
    # Boş stok kodu reddedilir
    def test_bos_stok_kodu_reddedilir(self):
        with self.assertRaises(ValueError):
            SiparisKalemi("  ", "Kalem", 10, 1)
    # Boş ürün adı reddedilir
    def test_bos_urun_adi_reddedilir(self):
        with self.assertRaises(ValueError):
            SiparisKalemi("A1", "", 10, 1)
    # Sıfır adet reddedilir
    def test_sifir_adet_reddedilir(self):
        with self.assertRaises(ValueError):
            SiparisKalemi("A1", "Kalem", 10, 0)
    # Negatif adet reddedilir
    def test_negatif_adet_reddedilir(self):
        with self.assertRaises(ValueError):
            SiparisKalemi("A1", "Kalem", 10, -2)
    # Ondalıklı adet reddedilir
    def test_ondalik_adet_reddedilir(self):
        with self.assertRaises(ValueError):
            SiparisKalemi("A1", "Kalem", 10, 1.5)
    # Bool adet reddedilir
    def test_bool_adet_reddedilir(self):
        with self.assertRaises(ValueError):
            SiparisKalemi("A1", "Kalem", 10, True)
    # Sıfır fiyat reddedilir
    def test_sifir_fiyat_reddedilir(self):
        with self.assertRaises(ValueError):
            SiparisKalemi("A1", "Kalem", 0, 1)
    # Metin fiyat reddedilir
    def test_metin_fiyat_reddedilir(self):
        with self.assertRaises(ValueError):
            SiparisKalemi("A1", "Kalem", "on", 1)
    # Setter geçersiz adedi sonradan da reddeder
    def test_setter_sonradan_da_dogrular(self):
        kalem = SiparisKalemi("A1", "Kalem", 10, 1)
        with self.assertRaises(ValueError):
            kalem.adet = -1
        self.assertEqual(kalem.adet, 1)
    # Sözlüğe çevirip geri okunabilir
    def test_sozluge_cevir_ve_geri_oku(self):
        kalem = SiparisKalemi("A1", "Kalem", 10, 3)
        kopya = SiparisKalemi.sozlukten_olustur(kalem.sozluge_cevir())
        self.assertEqual(kopya.sozluge_cevir(), kalem.sozluge_cevir())
    # Eksik alanlı sözlük reddedilir
    def test_eksik_alanli_kalem_sozlugu_reddedilir(self):
        with self.assertRaises(ValueError):
            SiparisKalemi.sozlukten_olustur({"stok_kodu": "A1"})
# Sipariş oluşturma testleri
class SiparisOlusturmaTestleri(unittest.TestCase):
    # Standart sipariş varsayılan durumla oluşur
    def test_standart_siparis_olusturulur(self):
        siparis = standart_siparis_uret()
        self.assertEqual(siparis.siparis_no, "SIP-00001")
        self.assertEqual(siparis.durum, "created")
        self.assertEqual(siparis.musteri_adi, "Ali Veli")
        self.assertEqual(len(siparis.urunler), 2)
        self.assertEqual(siparis.siparis_tarihi, date.today())
    # Soyut taban sınıf doğrudan oluşturulamaz
    def test_taban_sinif_soyuttur(self):
        with self.assertRaises(TypeError):
            SiparisTaban("SIP-1", "Ali", urunleri_uret())
    # Soyut stok arayüzü doğrudan oluşturulamaz
    def test_stok_arayuzu_soyuttur(self):
        with self.assertRaises(TypeError):
            StokArayuzuTaban()
    # Boş müşteri adı reddedilir
    def test_bos_musteri_reddedilir(self):
        with self.assertRaises(ValueError):
            standart_siparis_uret(musteri="   ")
    # Boş sipariş ID reddedilir
    def test_bos_siparis_no_reddedilir(self):
        with self.assertRaises(ValueError):
            standart_siparis_uret(siparis_no="")
    # Ürünsüz sipariş reddedilir
    def test_urunsuz_siparis_reddedilir(self):
        with self.assertRaises(ValueError):
            StandartSiparis("SIP-1", "Ali", [])
    # Ürün listesi SiparisKalemi dışında bir şey içeremez
    def test_kalem_olmayan_urun_reddedilir(self):
        with self.assertRaises(ValueError):
            StandartSiparis("SIP-1", "Ali", ["kalem"])
    # Tarih ISO metni olarak verilebilir
    def test_tarih_metinden_cevrilir(self):
        siparis = standart_siparis_uret(siparis_tarihi="2026-11-20")
        self.assertEqual(siparis.siparis_tarihi, date(2026, 11, 20))
    # Tarih datetime olarak verilirse date'e çevrilir
    def test_tarih_datetime_den_cevrilir(self):
        siparis = standart_siparis_uret(siparis_tarihi=datetime(2026, 11, 20, 15, 30))
        self.assertEqual(siparis.siparis_tarihi, date(2026, 11, 20))
    # Geçersiz tarih metni reddedilir
    def test_gecersiz_tarih_reddedilir(self):
        with self.assertRaises(ValueError):
            standart_siparis_uret(siparis_tarihi="yarın")
    # Müşteri adındaki fazla boşluklar temizlenir
    def test_musteri_ad_normallestirilir(self):
        siparis = standart_siparis_uret(musteri="Ali Veli")
        self.assertEqual(siparis.musteri_adi, "Ali Veli")
    # Aynı stok kod'lu ürünler birleştirilir
    def test_ayni_stok_kodlu_urunler_birlestirilir(self):
        urunler = [SiparisKalemi("A1", "Kalem", 10, 2), SiparisKalemi("A1","Kalem",10,3)]
        siparis = StandartSiparis("SIP-1","Ali",urunler)
        self.assertEqual(len(siparis.urunler), 1)
        self.assertEqual(siparis.urunler[0].adet, 5)
    # urunler özelliği dışarıdan değiştirilemez
    def test_urunler_degistirilemez_gorunumdur(self):
        siparis = standart_siparis_uret()
        self.assertIsInstance(siparis.urunler, tuple)
    # Sipariş ID'si salt okunurdur
    def test_siparis_no_salt_okunurdur(self):
        siparis = standart_siparis_uret()
        with self.assertRaises(AttributeError):
            siparis.siparis_no = "BASKA"
    # created durumunda ürün eklenebilir
    def test_created_durumunda_urun_eklenir(self):
        siparis = standart_siparis_uret()
        siparis.urun_ekle(SiparisKalemi("C3", "Silgi", 5, 4))
        self.assertEqual(len(siparis.urunler), 3)
    # created durumunda ürün çıkarılabilir
    def test_created_durumunda_urun_cikarilir(self):
        siparis = standart_siparis_uret()
        siparis.urun_cikar("A1")
        self.assertEqual(len(siparis.urunler), 1)
    # Son ürün çıkarılamaz
    def test_son_urun_cikarilamaz(self):
        siparis = StandartSiparis("SIP-1", "Ali", urunleri_uret([("A1", "Kalem", 10, 1)]))
        with self.assertRaises(ValueError):
            siparis.urun_cikar("A1")
    # Olmayan ürün çıkarılamaz
    def test_olmayan_urun_cikarilamaz(self):
        with self.assertRaises(ValueError):
            standart_siparis_uret().urun_cikar("YOK")
    # Onaylanmış siparişe ürün eklenemez
    def test_onaydan_sonra_urun_eklenemez(self):
        siparis = standart_siparis_uret()
        siparis.onayla()
        with self.assertRaises(ValueError):
            siparis.urun_ekle(SiparisKalemi("C3", "Silgi", 5, 1))
    # Onaylanmış siparişten ürün çıkarılamaz
    def test_onaydan_sonra_urun_cikarilamaz(self):
        siparis = standart_siparis_uret()
        siparis.onayla()
        with self.assertRaises(ValueError):
            siparis.urun_cikar("A1")
# Durum geçişi testleri
class DurumGecisiTestleri(unittest.TestCase):
    # Normal akış cretaed, approved, packed şeklinde ilerler
    def test_normal_akis(self):
        siparis = standart_siparis_uret()
        siparis.onayla()
        self.assertEqual(siparis.durum, "approved")
        siparis.paketle()
        self.assertEqual(siparis.durum, "packed")
    # created durumundan doğrudan packed olunamaz
    def test_onaydan_once_paketlenemez(self):
        with self.assertRaises(ValueError):
            standart_siparis_uret().paketle()
    # İptal edilen sipariş onaylanamaz
    def test_iptal_edilen_siparis_onaylanamaz(self):
        siparis = standart_siparis_uret()
        siparis.iptal_et()
        with self.assertRaises(ValueError):
            siparis.onayla()
    # İki kez iptal edilemez
    def test_iki_kez_iptal_edilemez(self):
        siparis = standart_siparis_uret()
        siparis.iptal_et()
        with self.assertRaises(ValueError):
            siparis.iptal_et()
    # İki kez onaylanamaz
    def test_iki_kez_onaylanamaz(self):
        siparis = standart_siparis_uret()
        siparis.onayla()
        with self.assertRaises(ValueError):
            siparis.onayla()
    # Geçersiz durum adı reddedilir
    def test_gecersiz_durum_adi_reddedilir(self):
        siparis = standart_siparis_uret()
        with self.assertRaises(ValueError):
            siparis.durum = "teslim_edildi"
    # Durum geçmişi her geçişi kaydeder
    def test_gecmis_her_gecisi_kaydeder(self):
        siparis = standart_siparis_uret()
        siparis.onayla()
        siparis.paketle()
        self.assertEqual([kayit[0] for kayit in siparis.gecmis], ["created", "approved", "packed"])
    # Geçiş kuralı statik metotla sorgulanabilir
    def test_gecis_kurali_statik_metotla_sorgulanir(self):
        self.assertTrue(SiparisTaban.gecis_gecerli_mi("created", "approved"))
        self.assertFalse(SiparisTaban.gecis_gecerli_mi("created", "packed"))
        self.assertFalse(SiparisTaban.gecis_gecerli_mi("cancelled", "approved"))
    # Geçerli durum listesi sınıf metoduyla alınır
    def test_gecerli_durumlar_sinif_metoduyla_alinir(self):
        self.assertEqual(StandartSiparis.gecerli_durumlari_getir(), ("created", "approved", "packed", "cancelled"))
    # İptal edilmiş sipariş aktif sayılmaz
    def test_aktif_mi(self):
        siparis = standart_siparis_uret()
        self.assertTrue(siparis.aktif_mi())
        siparis.iptal_et()
        self.assertFalse(siparis.aktif_mi())
# Tutar hesaplama testleri
class TutarHesaplamaTestleri(unittest.TestCase):
    # Standart sipariş ara toplam ve kargoyu toplar
    def test_standart_toplam(self):
        siparis = standart_siparis_uret(kargo_ucreti=15)
        self.assertEqual(siparis.ara_toplam, 45.0)
        self.assertEqual(siparis.toplam_hesapla(), 60.0)
    # toplam_tutar özelliği toplam_hesapla ile aynıdır
    def test_toplam_tutar_ozelligi(self):
        siparis = standart_siparis_uret(kargo_ucreti=15)
        self.assertEqual(siparis.toplam_tutar, siparis.toplam_hesapla())
    # Hızlı sipariş hızlı teslimat ücretini ekler
    def test_hizli_siparis_toplami(self):
        siparis = hizli_siparis_uret(hizli_teslimat_ucreti=30, kargo_ucreti=10)
        self.assertEqual(siparis.kargo_ucreti_hesapla(), 10.0)
        self.assertEqual(siparis.ek_tutar_hesapla(), 30.0)
        self.assertEqual(siparis.toplam_hesapla(), 85.0)
    # Kurumsal sipariş indirim uygular
    def test_kurumsal_toplam(self):
        siparis = kurumsal_siparis_uret(indirim_orani=0.2, kargo_ucreti=10)
        self.assertEqual(siparis.indirim_tutari, 9.0)
        self.assertEqual(siparis.toplam_hesapla(), 46.0)
    # İndirim sıfırsa kurumsal toplam ara toplama eşittir
    def test_kurumsal_indirimsiz_toplam(self):
        siparis = kurumsal_siparis_uret(indirim_orani=0)
        self.assertEqual(siparis.toplam_hesapla(), siparis.ara_toplam)
    # Aşırı indirim oranı reddedilir
    def test_kurumsal_indirim_siniri(self):
        with self.assertRaises(ValueError):
            kurumsal_siparis_uret(indirim_orani=0.9)
    # Negatif indirim oranı reddedilir
    def test_kurumsal_negatif_indirim(self):
        with self.assertRaises(ValueError):
            kurumsal_siparis_uret(indirim_orani=-0.1)
    # Negatif kargo ücreti reddedilir
    def test_negatif_kargo_reddedilir(self):
        with self.assertRaises(ValueError):
            standart_siparis_uret(kargo_ucreti=-5)
    # Şirket adı boş olamaz
    def test_sirket_adi_zorunludur(self):
        with self.assertRaises(ValueError):
            kurumsal_siparis_uret(sirket_adi=" ")
    # Standart siparişte sıfır gün teslimat reddedilir
    def test_standart_sifir_gun_reddedilir(self):
        with self.assertRaises(ValueError):
            standart_siparis_uret(teslimat_gunu=0)
    # Ürün eklenince toplam güncellenir
    def test_urun_eklenince_toplam_guncellenir(self):
        siparis = standart_siparis_uret()
        siparis.urun_ekle(SiparisKalemi("C3", "Silgi", 5, 4))
        self.assertEqual(siparis.ara_toplam, 65.0)
# Çok biçimlilik testleri
class CokBicimlilikTestleri(unittest.TestCase):
    # Aynı çağrı her türde farklı sonuç verir
    def test_ayni_cagri_farkli_sonuc_verir(self):
        siparisler =[ standart_siparis_uret(kargo_ucreti=20),hizli_siparis_uret(hizli_teslimat_ucreti=40),kurumsal_siparis_uret(indirim_orani=0.5),]
        toplamlar = [siparis.toplam_hesapla() for siparis in siparisler]
        self.assertEqual(toplamlar, [65.0, 85.0, 22.5])
    # Teslimat süresi türe göre değişir
    def test_teslimat_suresi_ture_gore_degisir(self):
        self.assertEqual(standart_siparis_uret().tahmini_teslimat_gunu_getir(), 5)
        self.assertEqual(hizli_siparis_uret().tahmini_teslimat_gunu_getir(), 1)
        self.assertEqual(kurumsal_siparis_uret().tahmini_teslimat_gunu_getir(), 3)
    # Tür adları farklıdır
    def test_siparis_tur_adlari(self):
        adlar = {standart_siparis_uret().siparis_turu_getir(), hizli_siparis_uret().siparis_turu_getir(), kurumsal_siparis_uret().siparis_turu_getir()}
        self.assertEqual(adlar, {"standart", "hizli", "kurumsal"})
    # ozet_yaz şablon metodu türe özgü değerleri kullanır
    def test_ozet_turune_ozgu_degerleri_kullanir(self):
        metin = hizli_siparis_uret(hizli_teslimat_ucreti=40).ozet_yaz()
        self.assertIn("[hizli]", metin)
        self.assertIn("85.00", metin)
    # Tüm alt sınıflar SiparisTaban örneğidir
    def test_tum_alt_siniflar_siparis_taban_ornegidir(self):
        for siparis in (standart_siparis_uret(), hizli_siparis_uret(), kurumsal_siparis_uret()):
            self.assertIsInstance(siparis, SiparisTaban)
    # str ve repr beklenen biçimdedir
    def test_str_ve_repr(self):
        siparis = standart_siparis_uret()
        self.assertEqual(str(siparis), siparis.ozet_yaz())
        self.assertIn("StandartSiparis", repr(siparis))
    # Ek tutar türe göre farklı hesaplanır
    def test_ek_tutar_ture_gore_farkli_hesaplanir(self):
        siparisler = [standart_siparis_uret(), hizli_siparis_uret(hizli_teslimat_ucreti=40), kurumsal_siparis_uret(indirim_orani=0.2)]
        self.assertEqual([siparis.ek_tutar_hesapla() for siparis in siparisler], [0.0, 40.0, -9.0])
    # Kargo ücreti tüm türlerde taban sınıftan gelir
    def test_kargo_ucreti_tum_turlerde_ortaktir(self):
        for uretici in (standart_siparis_uret, hizli_siparis_uret, kurumsal_siparis_uret):
            self.assertEqual(uretici(kargo_ucreti=7).kargo_ucreti_hesapla(), 7.0)
    # Negatif kargo ücreti hiçbir türde kabul edilmez
    def test_negatif_kargo_tum_turlerde_reddedilir(self):
        for uretici in (standart_siparis_uret, hizli_siparis_uret, kurumsal_siparis_uret):
            with self.assertRaises(ValueError):
                uretici(kargo_ucreti=-1)
    # Teslimat açıklaması türe göre farklı yazılır
    def test_teslimat_aciklamasi_ture_gore_farkli_yazilir(self):
        self.assertEqual(standart_siparis_uret(teslimat_gunu=4).teslimat_aciklamasi_getir(), "standart teslimat 4 gün")
        self.assertIn("ertesi gün", hizli_siparis_uret().teslimat_aciklamasi_getir())
        self.assertIn("%15", kurumsal_siparis_uret(indirim_orani=0.15).teslimat_aciklamasi_getir())
        # Sözlüğe çevirme ve geri okuma testleri
class SozlukDonusumTestleri(unittest.TestCase):
    # Her tür sözlükten aynen geri üretilir
    def test_tum_turler_sozlukten_geri_uretilir(self):
        siparisler = [standart_siparis_uret(teslimat_gunu=4, kargo_ucreti=12),hizli_siparis_uret(hizli_teslimat_ucreti=30, kargo_ucreti=5),
        kurumsal_siparis_uret(indirim_orani=0.15, kargo_ucreti=3),]
        for siparis in siparisler:
            kopya = SiparisServisi.sozlukten_siparis_uret(siparis.sozluge_cevir())
            self.assertEqual(type(kopya), type(siparis))
            self.assertEqual(kopya.sozluge_cevir(), siparis.sozluge_cevir())
    # Durum da geri okunur
    def test_durum_geri_yuklenir(self):
        siparis = standart_siparis_uret()
        siparis.onayla()
        kopya = StandartSiparis.sozlukten_olustur(siparis.sozluge_cevir())
        self.assertEqual(kopya.durum, "approved")
    # Geçersiz kayıtlı durum reddedilir
    def test_gecersiz_kayitli_durum_reddedilir(self):
        veri = standart_siparis_uret().sozluge_cevir()
        veri["durum"] = "kayip"
        with self.assertRaises(ValueError):
            StandartSiparis.sozlukten_olustur(veri)
    # Eksik alanlı veri reddedilir
    def test_eksik_alanli_siparis_verisi_reddedilir(self):
        veri = standart_siparis_uret().sozluge_cevir()
        del veri["musteri_adi"]
        with self.assertRaises(ValueError):
            StandartSiparis.sozlukten_olustur(veri)
    # Sözlük olmayan veri reddedilir
    def test_sozluk_olmayan_veri_reddedilir(self):
        with self.assertRaises(ValueError):
            StandartSiparis.sozlukten_olustur("sipariş")
    # siparis_turu olmayan veri reddedilir
    def test_sozlukte_siparis_turu_zorunludur(self):
        with self.assertRaises(ValueError):
            SiparisServisi.sozlukten_siparis_uret({"siparis_no": "X"})
# Repository testleri
class VeriDeposuTestleri(unittest.TestCase):
    # Her testte temiz bir veri deposu kurar
    def setUp(self):
        self.veri_deposu = SiparisVeriDeposu()
        self.birinci = standart_siparis_uret("SIP-1", "Ali Veli")
        self.ikinci = hizli_siparis_uret("SIP-2", "Ayşe Yılmaz")
        self.ucuncu = kurumsal_siparis_uret("SIP-3", "ali veli")
        for siparis in (self.birinci, self.ikinci, self.ucuncu):
            self.veri_deposu.ekle(siparis)
    # Eklenen kayıt ID ile bulunur
    def test_ekleme_ve_no_ile_bulma(self):
        self.assertIs(self.veri_deposu.no_ile_bul("SIP-1"), self.birinci)
        self.assertEqual(self.veri_deposu.say(), 3)
    # Olmayan ID için None döner
    def test_olmayan_no_none_doner(self):
        self.assertIsNone(self.veri_deposu.no_ile_bul("YOK"))
    # Aynı ID ikinci kez eklenemez
    def test_tekrar_eden_no_reddedilir(self):
        with self.assertRaises(ValueError):
            self.veri_deposu.ekle(standart_siparis_uret("SIP-1"))
    # Kayıt silinir ve döndürülür
    def test_kayit_silinir(self):
        silinen = self.veri_deposu.sil("SIP-2")
        self.assertIs(silinen, self.ikinci)
        self.assertFalse(self.veri_deposu.var_mi("SIP-2"))
    # Olmayan kayıt silinemez
    def test_olmayan_kayit_silinemez(self):
        with self.assertRaises(KeyError):
            self.veri_deposu.sil("YOK")
    # Müşteriye göre filtre büyük küçük harf duyarsızdır
    def test_musteriye_gore_bulma_harf_duyarsizdir(self):
        bulunan = self.veri_deposu.musteriye_gore_bul("ALI  veli")
        self.assertEqual({siparis.siparis_no for siparis in bulunan}, {"SIP-1", "SIP-3"})
    # Olmayan müşteri için boş liste döner
    def test_bilinmeyen_musteri_bos_liste_doner(self):
        self.assertEqual(self.veri_deposu.musteriye_gore_bul("Kimse"), [])
    # Duruma göre filtre çalışır
    def test_duruma_gore_bulma(self):
        self.ikinci.onayla()
        self.assertEqual(self.veri_deposu.duruma_gore_bul("approved"), [self.ikinci])
        self.assertEqual(len(self.veri_deposu.duruma_gore_bul("created")), 2)
    # Türe göre filtre çalışır
    def test_ture_gore_bulma(self):
        self.assertEqual(self.veri_deposu.ture_gore_bul("hizli"), [self.ikinci])
    # Güncelleme kayıtlı olmayan siparişte hata verir
    def test_kayitsiz_siparis_guncellenemez(self):
        with self.assertRaises(KeyError):
            self.veri_deposu.guncelle(standart_siparis_uret("YOK"))
    # Temizleme tüm kayıtları siler
    def test_temizleme_tum_kayitlari_siler(self):
        self.veri_deposu.temizle()
        self.assertEqual(self.veri_deposu.say(), 0)
    # Sınıf metodu hazır listeden veri deposu kurar
    def test_siparis_listesinden_veri_deposu_kurulur(self):
        veri_deposu = SiparisVeriDeposu.siparislerden_olustur([self.birinci, self.ikinci])
        self.assertEqual(veri_deposu.say(), 2)
    # İsim normalleştirme statik metodu çalışır
    def test_isim_normallestirme(self):
        self.assertEqual(SiparisVeriDeposu.isim_normallestir("  ALI   Veli "), "ali veli")
# JSON veri deposu testleri
class JsonVeriDeposuTestleri(unittest.TestCase):
    # Geçici dosya yolunu hazırlar
    def setUp(self):
        self.klasor = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.klasor.name, "siparisler.json")
    # Geçici klasörü siler
    def tearDown(self):
        self.klasor.cleanup()
    # Yeni veri deposu dosyadan kayıtları okur
    def test_json_kalicilik(self):
        veri_deposu = JsonSiparisVeriDeposu(self.path, SiparisServisi.sozlukten_siparis_uret)
        veri_deposu.ekle(standart_siparis_uret("SIP-1"))
        veri_deposu.ekle(kurumsal_siparis_uret("SIP-2"))
        yeniden_yuklenen = JsonSiparisVeriDeposu(self.path, SiparisServisi.sozlukten_siparis_uret)
        self.assertEqual(yeniden_yuklenen.say(), 2)
        self.assertIsInstance(yeniden_yuklenen.no_ile_bul("SIP-2"), KurumsalSiparis)
    # Güncelleme dosyaya yansır
    def test_guncelleme_dosyaya_yansir(self):
        veri_deposu = JsonSiparisVeriDeposu(self.path, SiparisServisi.sozlukten_siparis_uret)
        siparis = standart_siparis_uret("SIP-1")
        veri_deposu.ekle(siparis)
        siparis.onayla()
        veri_deposu.guncelle(siparis)
        yeniden_yuklenen = JsonSiparisVeriDeposu(self.path, SiparisServisi.sozlukten_siparis_uret)
        self.assertEqual(yeniden_yuklenen.no_ile_bul("SIP-1").durum, "approved")
    # Silme dosyaya yansır
    def test_silme_dosyaya_yansir(self):
        veri_deposu = JsonSiparisVeriDeposu(self.path, SiparisServisi.sozlukten_siparis_uret)
        veri_deposu.ekle(standart_siparis_uret("SIP-1"))
        veri_deposu.sil("SIP-1")
        yeniden_yuklenen = JsonSiparisVeriDeposu(self.path, SiparisServisi.sozlukten_siparis_uret)
        self.assertEqual(yeniden_yuklenen.say(), 0)
    # Bozuk JSON dosyası hata verir
    def test_bozuk_json_dosyasi_hata_verir(self):
        with open(self.path, "w", encoding="utf-8") as dosya:
            dosya.write("{bozuk")
        with self.assertRaises(ValueError):
            JsonSiparisVeriDeposu(self.path, SiparisServisi.sozlukten_siparis_uret)
    # Kökü liste olmayan dosya reddedilir
    def test_kok_liste_degilse_reddedilir(self):
        with open(self.path, "w", encoding="utf-8") as dosya:
            json.dump({"a": 1}, dosya)
        with self.assertRaises(ValueError):
            JsonSiparisVeriDeposu(self.path, SiparisServisi.sozlukten_siparis_uret)
    # Çağrılabilir olmayan factory reddedilir
    def test_uretici_fonksiyon_olmali(self):
        with self.assertRaises(TypeError):
            JsonSiparisVeriDeposu(self.path, "fabrika")
    # Yazılamayan yol hata verir
    def test_yazilamayan_yol_hata_verir(self):
        veri_deposu = JsonSiparisVeriDeposu(os.path.join(self.klasor.name, "yok", "siparisler.json"), SiparisServisi.sozlukten_siparis_uret)
        with self.assertRaises(OSError):
            veri_deposu.ekle(standart_siparis_uret("SIP-1"))
# Depo çökmesini taklit eden test arayüzü
class HataVerenArayuz(BellekStokArayuzu):
    # İkinci üründe bilerek hata verir
    def stok_azalt(self, stok_kodu, adet):
        if stok_kodu == "B2":
            raise RuntimeError("depo çöktü")
        super().stok_azalt(stok_kodu, adet)
# Servis katmanı testleri
class ServisTestleri(unittest.TestCase):
    # Her testte servis ve stok kurar
    def setUp(self):
        self.veri_deposu = SiparisVeriDeposu()
        self.stok = BellekStokArayuzu(dict(BASLANGIC_STOKU))
        self.servis = SiparisServisi(self.veri_deposu, self.stok)
        self.satirlar = [dict(satir) for satir in URUN_SATIRLARI]
    # Servis her türde sipariş oluşturur
    def test_her_turde_siparis_olusturulur(self):
        standart = self.servis.siparis_olustur("standart", "Ali", self.satirlar, kargo_ucreti=10)
        hizli = self.servis.siparis_olustur("hizli", "Ali", self.satirlar, hizli_teslimat_ucreti=20)
        kurumsal = self.servis.siparis_olustur("kurumsal", "Ali", self.satirlar, sirket_adi="Hitit", indirim_orani=0.1)
        self.assertIsInstance(standart, StandartSiparis)
        self.assertIsInstance(hizli, HizliSiparis)
        self.assertIsInstance(kurumsal, KurumsalSiparis)
        self.assertEqual(self.veri_deposu.say(), 3)
    # Otomatik ID'ler benzersiz ve sıralıdır
    def test_otomatik_nolar_sirali_ve_benzersizdir(self):
        birinci = self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        ikinci = self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        self.assertEqual(birinci.siparis_no, "SIP-00001")
        self.assertEqual(ikinci.siparis_no, "SIP-00002")
    # Elle verilen ID ile çakışmayan otomatik ID üretilir
    def test_otomatik_no_mevcut_nolari_atlar(self):
        self.servis.siparis_olustur("standart", "Ali", self.satirlar, siparis_no="SIP-00001")
        created = self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        self.assertEqual(created.siparis_no, "SIP-00002")
    # Bilinmeyen tür reddedilir
    def test_bilinmeyen_siparis_turu_reddedilir(self):
        with self.assertRaises(ValueError):
         self.servis.siparis_olustur("uzay", "Ali", self.satirlar)
    # Tür adı büyük harfle de çalışır
    def test_tur_adi_buyuk_harfle_de_calisir(self):
        siparis = self.servis.siparis_olustur("HIZLI", "Ali", self.satirlar)
        self.assertIsInstance(siparis, HizliSiparis)
    # Kurumsal siparişte şirket adı eksikse hata verir
    def test_kurumsal_siparis_sirket_adi_ister(self):
        with self.assertRaises(ValueError):
            self.servis.siparis_olustur("kurumsal", "Ali", self.satirlar)
    # Bilinmeyen seçenek TypeError verir
    def test_bilinmeyen_secenek_reddedilir(self):
        with self.assertRaises(ValueError):
            self.servis.siparis_olustur("standart", "Ali", self.satirlar, renk="mavi")
    # Hatalı ürün satırı reddedilir
    def test_hatali_urun_satiri_reddedilir(self):
        with self.assertRaises(ValueError):
            self.servis.siparis_olustur("standart", "Ali", [{"stok_kodu": "A1"}])
    # Ürünler liste değilse reddedilir
    def test_urunler_liste_olmali(self):
        with self.assertRaises(ValueError):
            self.servis.siparis_olustur("standart", "Ali", "kalem")
    # Ürün satırı sözlük dışında bir şeyse reddedilir
    def test_urun_satiri_yanlis_tipte_reddedilir(self):
        with self.assertRaises(ValueError):
            self.servis.siparis_olustur("standart", "Ali", [42])
    # Aynı ID ile iki sipariş oluşturulamaz
    def test_ayni_no_iki_kez_kullanilamaz(self):
        self.servis.siparis_olustur("standart", "Ali", self.satirlar, siparis_no="X1")
        with self.assertRaises(ValueError):
            self.servis.siparis_olustur("standart", "Ali", self.satirlar, siparis_no="X1")
    # Olmayan sipariş KeyError verir
    def test_olmayan_siparis_hata_verir(self):
        with self.assertRaises(KeyError):
            self.servis.siparis_getir("YOK")
    # Onay stoğu düşürür
    def test_onay_stogu_dusurur(self):
        siparis = self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        self.servis.siparisi_onayla(siparis.siparis_no)
        self.assertEqual(siparis.durum, "approved")
        self.assertEqual(self.stok.adet_getir("A1"), 8)
        self.assertEqual(self.stok.adet_getir("B2"), 4)
    # Yetersiz stokta onay reddedilir ve stok değişmez
    def test_yetersiz_stokta_onay_reddedilir(self):
        satirlar = [{"stok_kodu": "A1", "ad": "Kalem", "birim_fiyat": 10, "adet": 99}]
        siparis = self.servis.siparis_olustur("standart", "Ali", satirlar)
        with self.assertRaises(ValueError):
            self.servis.siparisi_onayla(siparis.siparis_no)
        self.assertEqual(siparis.durum, "created")
        self.assertEqual(self.stok.adet_getir("A1"), 10)
    # Depoda hiç olmayan ürün onayı engeller
    def test_bilinmeyen_stok_kodu_onayi_engeller(self):
        satirlar = [{"stok_kodu": "Z9", "ad": "Hayalet", "birim_fiyat": 10, "adet": 1}]
        siparis = self.servis.siparis_olustur("standart", "Ali", satirlar)
        with self.assertRaises(ValueError):
            self.servis.siparisi_onayla(siparis.siparis_no)
    # Düşürme sırasında hata olursa önceki düşüşler geri alınır
    def test_hata_olursa_stok_geri_alinir(self):
        arayuz = HataVerenArayuz(dict(BASLANGIC_STOKU))
        servis = SiparisServisi(SiparisVeriDeposu(), arayuz)
        siparis = servis.siparis_olustur("standart", "Ali", self.satirlar)
        with self.assertRaises(RuntimeError):
            servis.siparisi_onayla(siparis.siparis_no)
        self.assertEqual(arayuz.adet_getir("A1"), 10)
        self.assertEqual(siparis.durum, "created")
    # İki kez onay denemesi stoğu iki kez düşürmez
    def test_iki_kez_onay_stogu_iki_kez_dusurmez(self):
        siparis = self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        self.servis.siparisi_onayla(siparis.siparis_no)
        with self.assertRaises(ValueError):
            self.servis.siparisi_onayla(siparis.siparis_no)
        self.assertEqual(self.stok.adet_getir("A1"), 8)
    # Stok arayüzü olmadan da onay çalışır
    def test_stok_arayuzu_olmadan_onay_calisir(self):
        servis = SiparisServisi(SiparisVeriDeposu())
        siparis = servis.siparis_olustur("standart", "Ali", self.satirlar)
        servis.siparisi_onayla(siparis.siparis_no)
        self.assertEqual(siparis.durum, "approved")
    # geçersiz stok arayüzü tipi reddedilir
    def test_stok_arayuzu_tipi_denetlenir(self):
        with self.assertRaises(TypeError):
            SiparisServisi(SiparisVeriDeposu(), stok_arayuzu=object())
    # Paketleme yalnızca onaylı siparişte olur
    def test_paketleme_onay_gerektirir(self):
        siparis = self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        with self.assertRaises(ValueError):
            self.servis.siparisi_paketle(siparis.siparis_no)
        self.servis.siparisi_onayla(siparis.siparis_no)
        self.servis.siparisi_paketle(siparis.siparis_no)
        self.assertTrue(self.servis.siparis_paketlendi_mi(siparis.siparis_no))
    # Onaylı siparişin iptali stoğu geri ekler
    def test_iptal_stogu_geri_ekler(self):
        siparis = self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        self.servis.siparisi_onayla(siparis.siparis_no)
        self.servis.siparisi_iptal_et(siparis.siparis_no)
        self.assertEqual(siparis.durum, "cancelled")
        self.assertEqual(self.stok.adet_getir("A1"), 10)
    # Henüz onaylanmamış siparişin iptali stoğa dokunmaz
    def test_onaysiz_siparis_iptali_stoga_dokunmaz(self):
        siparis = self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        self.servis.siparisi_iptal_et(siparis.siparis_no)
        self.assertEqual(self.stok.adet_getir("A1"), 10)
    # İptal edilmiş sipariş tekrar iptal edilemez ve stok şişmez
    def test_iki_kez_iptal_stogu_sisirmez(self):
        siparis = self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        self.servis.siparisi_onayla(siparis.siparis_no)
        self.servis.siparisi_iptal_et(siparis.siparis_no)
        with self.assertRaises(ValueError):
            self.servis.siparisi_iptal_et(siparis.siparis_no)
        self.assertEqual(self.stok.adet_getir("A1"), 10)
    # Servis tutarı türe göre hesaplar
    def test_siparis_toplami_turune_gore_hesaplanir(self):
        siparis = self.servis.siparis_olustur("hizli", "Ali", self.satirlar, hizli_teslimat_ucreti=20, kargo_ucreti=5)
        self.assertEqual(self.servis.siparis_toplami_hesapla(siparis.siparis_no), 70.0)
    # Türe göre toplamlar iptalleri saymaz
    def test_ture_gore_toplamlar_iptalleri_saymaz(self):
        self.servis.siparis_olustur("standart", "Ali", self.satirlar, kargo_ucreti=5)
        self.servis.siparis_olustur("standart", "Veli", self.satirlar, kargo_ucreti=5)
        iptal_edilen = self.servis.siparis_olustur("hizli", "Ali", self.satirlar, hizli_teslimat_ucreti=20)
        self.servis.siparisi_iptal_et(iptal_edilen.siparis_no)
        self.assertEqual(self.servis.ture_gore_toplamlar_hesapla(), {"standart": 100.0})
    # Müşteriye göre listeleme çalışır
    def test_musteriye_gore_listeleme(self):
        self.servis.siparis_olustur("standart", "Ali Veli", self.satirlar)
        self.servis.siparis_olustur("standart", "Ayşe", self.satirlar)
        self.assertEqual(len(self.servis.musteriye_gore_listele("ali veli")), 1)
    # Duruma göre listeleme çalışır
    def test_duruma_gore_listeleme(self):
        birinci = self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        self.servis.siparis_olustur("standart", "Veli", self.satirlar)
        self.servis.siparisi_onayla(birinci.siparis_no)
        self.assertEqual(len(self.servis.duruma_gore_listele("approved")), 1)
    # Geçersiz durumla listeleme reddedilir
    def test_gecersiz_durumla_listeleme_reddedilir(self):
        with self.assertRaises(ValueError):
            self.servis.duruma_gore_listele("kayip")
    # Paketlenmiş siparişler ayrıca listelenir
    def test_paketlenmis_siparisler_listelenir(self):
        siparis = self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        self.servis.siparisi_onayla(siparis.siparis_no)
        self.servis.siparisi_paketle(siparis.siparis_no)
        self.assertEqual(self.servis.paketlenmis_siparisleri_listele(), [siparis])
    # Durum sayıları tüm durumları içerir
    def test_durum_sayilari_tum_durumlari_icerir(self):
        siparis = self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        self.servis.siparisi_onayla(siparis.siparis_no)
        sayilar = self.servis.duruma_gore_say()
        self.assertEqual(sayilar, {"created": 0, "approved": 1, "packed": 0, "cancelled": 0})
    # Günlük rapor yalnızca o günün siparişlerini sayar
    def test_gunluk_rapor(self):
        self.servis.siparis_olustur("standart", "Ali", self.satirlar, siparis_tarihi="2026-11-20", kargo_ucreti=5)
        self.servis.siparis_olustur("hizli", "Veli", self.satirlar, siparis_tarihi="2026-11-20", hizli_teslimat_ucreti=15)
        iptal_edilen = self.servis.siparis_olustur("standart", "Can", self.satirlar, siparis_tarihi="2026-11-20")
        self.servis.siparis_olustur("standart", "Eski", self.satirlar, siparis_tarihi="2026-11-01")
        self.servis.siparisi_iptal_et(iptal_edilen.siparis_no)
        rapor = self.servis.gunluk_rapor_uret("2026-11-20")
        self.assertEqual(rapor["order_count"], 3)
        self.assertEqual(rapor["cancelled_count"], 1)
        self.assertEqual(rapor["total_revenue"], 110.0)
        self.assertEqual(rapor["average_order_amount"], 55.0)
        self.assertEqual(rapor["type_counts"], {"standart": 2, "hizli": 1})
    # Siparişsiz günün raporu sıfırlarla döner
    def test_siparissiz_gun_raporu_sifir_doner(self):
        rapor = self.servis.gunluk_rapor_uret("2020-01-01")
        self.assertEqual(rapor["order_count"], 0)
        self.assertEqual(rapor["average_order_amount"], 0.0)
    # Tarih verilmezse bugün kullanılır
    def test_tarih_verilmezse_bugun_kullanilir(self):
        self.servis.siparis_olustur("standart", "Ali", self.satirlar)
        self.assertEqual(self.servis.gunluk_rapor_uret()["order_count"], 1)
    # Rapor metni önemli alanları içerir
    def test_gunluk_rapor_metni_bicimlenir(self):
        self.servis.siparis_olustur("standart", "Ali", self.satirlar, siparis_tarihi="2026-11-20")
        metin = SiparisServisi.gunluk_raporu_bicimle(self.servis.gunluk_rapor_uret("2026-11-20"))
        self.assertIn("2026-11-20", metin)
        self.assertIn("Toplam sipariş : 1", metin)
    # Statik yardımcı ürün satırlarını oluşturur
    def test_urunleri_olusturma_statik_metodu(self):
        urunler = SiparisServisi.urunleri_olustur(self.satirlar)
        self.assertEqual([kalem.stok_kodu for kalem in urunler], ["A1", "B2"])
    # Sınıf metodu tür adından sınıf bulur
    def test_siparis_sinifi_bulunur(self):
        self.assertIs(SiparisServisi.siparis_sinifi_bul("standart"), StandartSiparis)
    # JSON veri deposu ile servis kalıcı çalışır
    def test_servis_json_veri_deposuyla_calisir(self):
        with tempfile.TemporaryDirectory() as klasor:
            yol = os.path.join(klasor, "siparisler.json")
            servis = SiparisServisi(JsonSiparisVeriDeposu(yol, SiparisServisi.sozlukten_siparis_uret), self.stok)
            siparis = servis.siparis_olustur("standart", "Ali", self.satirlar)
            servis.siparisi_onayla(siparis.siparis_no)
            yeniden_yuklenen = JsonSiparisVeriDeposu(yol, SiparisServisi.sozlukten_siparis_uret)
            self.assertEqual(yeniden_yuklenen.no_ile_bul(siparis.siparis_no).durum, "approved")
# Stok arayüzü testleri
class StokArayuzuTestleri(unittest.TestCase):
    # Bellek içi stok negatif başlangıç miktarını reddeder
    def test_negatif_baslangic_stogu_reddedilir(self):
        with self.assertRaises(ValueError):
            BellekStokArayuzu({"A1": -1})
    # Bellek içi stok sözlük dışı veriyi reddeder
    def test_stok_verisi_sozluk_olmali(self):
        with self.assertRaises(ValueError):
            BellekStokArayuzu([("A1", 1)])
    # Yetmeyen stok düşürülemez
    def test_cok_fazla_azaltilamaz(self):
        arayuz = BellekStokArayuzu({"A1": 1})
        with self.assertRaises(ValueError):
            arayuz.stok_azalt("A1", 2)
    # Artırma yeni SKU'yu da kaydeder
    def test_artirma_yeni_stok_kodunu_ekler(self):
        arayuz = BellekStokArayuzu({})
        arayuz.stok_artir("N1", 4)
        self.assertEqual(arayuz.adet_getir("N1"), 4)
    # Fonksiyon sarmalayıcı depo fonksiyonlarını çağırır
    def test_fonksiyon_arayuzu_depo_fonksiyonlarini_cagirir(self):
        cagrilar = []
        arayuz = FonksiyonStokArayuzu(lambda stok_kodu, adet: True,lambda stok_kodu, adet: cagrilar.append(("dec", stok_kodu, adet)),lambda stok_kodu, adet:
        cagrilar.append(("inc", stok_kodu, adet)),)
        self.assertTrue(arayuz.stok_var_mi("A1", 1))
        arayuz.stok_azalt("A1", 2)
        arayuz.stok_artir("A1", 2)
        self.assertEqual(cagrilar, [("dec", "A1", 2), ("inc", "A1", 2)])
    # Çağrılabilir olmayan fonksiyon reddedilir
    def test_fonksiyon_olmayan_arguman_reddedilir(self):
        with self.assertRaises(TypeError):
            FonksiyonStokArayuzu(None, print, print)
    # Statik ID üretici biçimi doğru verir
    def test_siparis_no_uretimi(self):
        self.assertEqual(SiparisTaban.siparis_no_uret(7), "SIP-00007")
        self.assertEqual(SiparisTaban.siparis_no_uret(12, on_ek="ORD"), "ORD-00012")
    # Geçersiz numara reddedilir
    def test_gecersiz_numara_reddedilir(self):
        with self.assertRaises(ValueError):
            SiparisTaban.siparis_no_uret(0)
# Düzeltilen açıklar için ek testler
class DuzeltmeTestleri(unittest.TestCase):
    # Sonsuz ve sayı olmayan tutarlar reddedilir
    def test_nan_ve_inf_tutar_reddedilir(self):
        for deger in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                SiparisKalemi("A1", "Kalem", deger, 1)
            with self.assertRaises(ValueError):
                standart_siparis_uret(kargo_ucreti=deger)
    # Dışarıdan kalem değiştirmek siparişi etkilemez
    def test_urunler_kopya_doner(self):
        siparis = standart_siparis_uret()
        siparis.urunler[0].adet = 99
        self.assertEqual(siparis.urunler[0].adet, 2)
    # Verilen kalem nesnesi sonradan değiştirilirse sipariş etkilenmez
    def test_verilen_kalem_siparisle_paylasilmaz(self):
        kalem = SiparisKalemi("Z9", "Silgi", 5, 1)
        siparis = StandartSiparis("SIP-00009", "Ali", [kalem])
        kalem.adet = 50
        self.assertEqual(siparis.urunler[0].adet, 1)
    # Onaylı siparişte kalem oynatılsa da iptal doğru miktarı iade eder
    def test_iptal_dogru_miktari_iade_eder(self):
        stok = BellekStokArayuzu({"A1": 10, "B2": 5})
        servis = SiparisServisi(SiparisVeriDeposu(), stok)
        siparis = servis.siparis_olustur("standart", "Ali", URUN_SATIRLARI)
        servis.siparisi_onayla(siparis.siparis_no)
        siparis.urunler[0].adet = 9
        servis.siparisi_iptal_et(siparis.siparis_no)
        self.assertEqual(stok.adet_getir("A1"), 10)
    # Stok arayüzü geçersiz miktarı reddeder
    def test_stok_arayuzu_gecersiz_miktari_reddeder(self):
        stok = BellekStokArayuzu(BASLANGIC_STOKU)
        for islem in (stok.stok_artir, stok.stok_azalt, stok.stok_var_mi):
            for deger in (-5, 0, 1.5, True):
                with self.assertRaises(ValueError):
                    islem("A1", deger)
    # Geçmişi durumla tutarsız kayıt reddedilir
    def test_tutarsiz_gecmis_reddedilir(self):
        veri = standart_siparis_uret().sozluge_cevir()
        veri["durum"] = "packed"
        with self.assertRaises(ValueError):
            StandartSiparis.sozlukten_olustur(veri)
    # Ürünleri liste olmayan kayıt ValueError verir
    def test_urunler_liste_degilse_valueerror(self):
        veri = standart_siparis_uret().sozluge_cevir()
        veri["urunler"] = None
        with self.assertRaises(ValueError):
            StandartSiparis.sozlukten_olustur(veri)
    # Geçersiz veri deposu servis kurulurken reddedilir
    def test_gecersiz_veri_deposu_reddedilir(self):
        with self.assertRaises(TypeError):
            SiparisServisi(None)
    # Dosyaya yazılamazsa json deposu belleği geri alır
    def test_json_yazma_hatasinda_bellek_geri_alinir(self):
        veri_deposu = JsonSiparisVeriDeposu(os.path.join(tempfile.gettempdir(), "yok_klasor_xyz", "s.json"), SiparisServisi.sozlukten_siparis_uret)
        with self.assertRaises(OSError):
            veri_deposu.ekle(standart_siparis_uret())
        self.assertEqual(veri_deposu.say(), 0)
    # Depo güncellemesi başarısızsa onay stok ve durumu geri alır
    def test_onay_depo_hatasinda_geri_alinir(self):
        # Güncellemesi başarısız olan sahte veri deposu
        class BozukDepo(SiparisVeriDeposu):
            # Güncellemeyi her zaman başarısız yapar
            def guncelle(self, siparis):
                raise OSError("disk")
        stok = BellekStokArayuzu(BASLANGIC_STOKU)
        servis = SiparisServisi(BozukDepo(), stok)
        siparis = servis.siparis_olustur("standart", "Ali", URUN_SATIRLARI)
        with self.assertRaises(OSError):
            servis.siparisi_onayla(siparis.siparis_no)
        self.assertEqual(stok.adet_getir("A1"), 10)
        self.assertEqual(siparis.durum, "created")
if __name__ == "__main__":
    unittest.main()

