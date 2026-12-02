import os
import tempfile
from app.modules.module_2 import BellekStokArayuzu, JsonSiparisVeriDeposu, SiparisServisi, SiparisVeriDeposu
# Demo için dışarıdan verilen depo stoğu
STOK_VERISI = {"TEL-001": 20, "KLV-002": 10, "MSE-003": 3, "KLN-004": 50}
# Demo için dışarıdan verilen sipariş senaryoları
SIPARIS_VERISI = [
    {"tur": "standart",
    "musteri": "Ali Veli",
    "tarih": "2026-11-20",
    "urunler": [
            {"stok_kodu": "TEL-001", "ad": "Telefon Kılıfı", "birim_fiyat": 150, "adet": 2},
            {"stok_kodu": "KLN-004", "ad": "Kalem", "birim_fiyat": 12.5, "adet": 10},],
        "secenekler": {"teslimat_gunu": 4, "kargo_ucreti": 29.9},
    },
    {
        "tur": "hizli",
        "musteri": "Ayşe Yılmaz",
        "tarih": "2026-11-20",
        "urunler": [{"stok_kodu": "KLV-002", "ad": "Klavye", "birim_fiyat": 650, "adet": 1}],
        "secenekler": {"hizli_teslimat_ucreti": 49.9, "kargo_ucreti": 29.9},
    },
    {
        "tur": "kurumsal",
        "musteri": "Mehmet Kaya",
        "tarih": "2026-11-20",
        "urunler": [{"stok_kodu": "KLV-002", "ad": "Klavye", "birim_fiyat": 650, "adet": 5}],
        "secenekler": {"sirket_adi": "Hitit Teknoloji A.Ş.", "indirim_orani": 0.15, "kargo_ucreti": 0},
    },
    {
        "tur": "standart",
        "musteri": "ali veli",
        "tarih": "2026-11-21",
        "urunler": [{"stok_kodu": "MSE-003", "ad": "Mouse", "birim_fiyat": 220, "adet": 5}],
        "secenekler": {},
    },
]
   # Bir bölüm başlığı yazdırır
def baslik_yazdir(metin):
    print(f"\n--- {metin} ---")
# Sipariş senaryolarını servis üzerinden oluşturur
def siparisleri_olustur(servis):
    siparisler = []
    for satir in SIPARIS_VERISI:
        siparis = servis.siparis_olustur(satir["tur"], satir["musteri"], satir["urunler"], siparis_tarihi=satir["tarih"], **satir["secenekler"])
        siparisler.append(siparis)
        print("Oluşturuldu:", siparis.ozet_yaz())
    return siparisler
# Aynı çağrının türe göre farklı sonuç verdiğini gösterir
def cok_bicimliligi_goster(siparisler):
    for siparis in siparisler:
        print(f"{siparis.siparis_no} {siparis.siparis_turu_getir():9} ek_tutar={siparis.ek_tutar_hesapla():8.2f} toplam={siparis.toplam_hesapla():9.2f} teslimat={siparis.tahmini_teslimat_gunu_getir()} gün")
# Beklenen hataların program çökmeden yakalandığını gösterir
def hata_yonetimini_goster(servis, siparisler):
    denemeler = [
        ("Yetersiz stok ile onay", lambda: servis.siparisi_onayla(siparisler[3].siparis_no)),
        ("İptal edilmiş siparişi paketleme", lambda: servis.siparisi_paketle(siparisler[2].siparis_no)),
        ("Olmayan sipariş", lambda: servis.siparis_getir("SIP-99999")),
        ("Bilinmeyen tür", lambda: servis.siparis_olustur("uzay", "Ali", SIPARIS_VERISI[0]["urunler"])),
        ("Negatif adet", lambda: servis.siparis_olustur("standart", "Ali", [{"stok_kodu": "X", "ad": "Y", "birim_fiyat": 5, "adet": -1}])),
    ]
    for baslik, islem in denemeler:
        try:
            islem()
        except (ValueError, KeyError, TypeError) as hata:
            print(f"{baslik}: {type(hata).__name__} -> {hata}")
# json veri deposu ile kalıcılığı gösterir
def json_kaliciligini_goster(siparisler):
    with tempfile.TemporaryDirectory() as klasor:
        yol = os.path.join(klasor, "siparisler.json")
        veri_deposu = JsonSiparisVeriDeposu(yol, SiparisServisi.sozlukten_siparis_uret)
        for siparis in siparisler:
            veri_deposu.ekle(siparis)
        yeniden_yuklenen = JsonSiparisVeriDeposu(yol, SiparisServisi.sozlukten_siparis_uret)
        print(f"Dosyaya yazılan: {veri_deposu.say()}, tekrar okunan: {yeniden_yuklenen.say()}")
        for siparis in yeniden_yuklenen.tumunu_getir():
            print("  ", siparis.ozet_yaz())
# Modül 2 için çalışabilir demo senaryosunu yürütür
def ana_akis():
    stok = BellekStokArayuzu(STOK_VERISI)
    servis = SiparisServisi(SiparisVeriDeposu(), stok)
    baslik_yazdir("Sipariş oluşturma")
    siparisler = siparisleri_olustur(servis)
    baslik_yazdir("Çok biçimlilik")
    cok_bicimliligi_goster(siparisler)
    baslik_yazdir("Onaylama (stok kontrolü ve düşme)")
    servis.siparisi_onayla(siparisler[0].siparis_no)
    servis.siparisi_onayla(siparisler[1].siparis_no)
    servis.siparisi_onayla(siparisler[2].siparis_no)
    print("TEL-001 stok:", stok.adet_getir("TEL-001"), "| KLV-002 stok:", stok.adet_getir("KLV-002"))
    baslik_yazdir("Paketleme ve iptal")
    servis.siparisi_paketle(siparisler[0].siparis_no)
    servis.siparisi_paketle(siparisler[1].siparis_no)
    servis.siparisi_iptal_et(siparisler[2].siparis_no)
    print("İptal sonrası KLV-002 stok:", stok.adet_getir("KLV-002"))
    print("Paketlenmiş siparişler:", [siparis.siparis_no for siparis in servis.paketlenmis_siparisleri_listele()])
    baslik_yazdir("Hata yönetimi")
    hata_yonetimini_goster(servis, siparisler)
    baslik_yazdir("Listeleme ve raporlar")
    print("Ali Veli siparişleri:", [siparis.siparis_no for siparis in servis.musteriye_gore_listele("Ali Veli")])
    print("Türe göre ciro:", servis.ture_gore_toplamlar_hesapla())
    print("Durum sayıları:", servis.duruma_gore_say())
    print(SiparisServisi.gunluk_raporu_bicimle(servis.gunluk_rapor_uret("2026-11-20")))
    baslik_yazdir("JSON kalıcılığı")
    json_kaliciligini_goster(siparisler)
if __name__ == "__main__":
    ana_akis()
