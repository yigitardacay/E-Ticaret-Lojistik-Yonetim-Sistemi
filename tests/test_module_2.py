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
        siparis = standart_siparis_uret(musteri="  Ali    Veli ")
        self.assertEqual(siparis.musteri_adi, "Ali Veli")
    # Aynı stok kod'lu ürünler birleştirilir
    def test_ayni_stok_kodlu_urunler_birlestirilir(self):
        urunler = [SiparisKalemi("A1", "Kalem", 10, 2), SiparisKalemi("A1", "Kalem", 10, 3)]
        siparis = StandartSiparis("SIP-1", "Ali", urunler)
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
    # Normal akış olusturuldu, onaylandı, paketlendi şeklinde ilerler
    def test_normal_akis(self):
        siparis = standart_siparis_uret()
        siparis.onayla()
        self.assertEqual(siparis.durum, "onaylandı")
        siparis.paketle()
        self.assertEqual(siparis.durum, "paketlendi")
    # oluşturulmus durumundan doğrudan paketlendi olunamaz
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
        self.assertEqual([kayit[0] for kayit in siparis.gecmis], ["olusturuldu", "onaylandı", "paketlendi"])

    # Geçiş kuralı statik metotla sorgulanabilir
    def test_gecis_kurali_statik_metotla_sorgulanir(self):
        self.assertTrue(SiparisTaban.gecis_gecerli_mi("olusturuldu", "onaylandı"))
        self.assertFalse(SiparisTaban.gecis_gecerli_mi("olusturuldu", "paketlendi"))
        self.assertFalse(SiparisTaban.gecis_gecerli_mi("iptal_edildi", "onaylandı"))

    # Geçerli durum listesi sınıf metoduyla alınır
    def test_gecerli_durumlar_sinif_metoduyla_alinir(self):
        self.assertEqual(StandartSiparis.gecerli_durumlari_getir(), ("olusturuldu", "onaylandı", "paketlendi", "iptal_edildi"))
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
