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
