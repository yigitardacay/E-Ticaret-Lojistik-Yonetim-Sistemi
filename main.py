from app.modules.module_1 import (
    DepoHatasi,
    DepoRepository,
    DepoServisi,
    ColdChainItem,
    FragileItem,
    HazardousItem,
    StandardItem,
)
from app.modules.module_2 import (
    FonksiyonStokArayuzu,
    SiparisServisi,
    SiparisVeriDeposu,
)
from app.modules.module_3.exceptions import KargoHatasi
from app.modules.module_3.implementations import (
    KirilganKargo,
    SogukZincirKargo,
    StandartKargo,
)
from app.modules.module_3.repository import KargoRepository
from app.modules.module_3.service import KargoServisi
from app.modules.module_4 import (
    HasarliUrunIadesi,
    IadeDeposu,
    IadeHatasi,
    IadeServisi,
    MusteriTercihiIadesi,
)


# Konsol çıktılarında okunabilir bölüm başlığı yazdırır
def baslik_yazdir(baslik):
    print("\n" + "=" * 68)
    print(baslik)
    print("=" * 68)


# Modül 1: Depo havuzunu oluşturur, bölüm kapasitelerini tanımlar ve ürünleri yerleştirir
def depoyu_hazirla():
    depo_repo = DepoRepository()
    depo_servisi = DepoServisi(depo_repo, varsayilan_raf_kapasitesi=150)

    depo_servisi.bolum_kapasitesi_tanimla("SOGUK-A", 80)
    depo_servisi.bolum_kapasitesi_tanimla("HASSAS-C", 50)
    depo_servisi.bolum_kapasitesi_tanimla("TEHLIKE-B", 60)

    urunler = [
        StandardItem("Kablosuz Klavye", "URN-101", "SKU-KLV-01", "R1", "GENEL-A", "Elektronik", 50, "in_stock", "karton_kutu", 15),
        StandardItem("Telefon Kılıfı", "URN-102", "SKU-TEL-02", "R2", "GENEL-A", "Aksesuar", 40, "in_stock", "koruyucu_kutu", 10),
        ColdChainItem("Soğuk Zincir İlaç", "URN-201", "SKU-ILC-01", "R1", "SOGUK-A", "Sağlık", 30, "in_stock", 4.0, "2027-06-30"),
        FragileItem("Kristal Avize", "URN-301", "SKU-AVZ-01", "R1", "HASSAS-C", "Aydınlatma", 15, "in_stock", "yuksek"),
        HazardousItem("Endüstriyel Çözücü", "URN-401", "SKU-COZ-01", "R1", "TEHLIKE-B", "Kimyasal", 20, "in_stock", "yanici", True),
    ]
    depo_servisi.toplu_urun_yerlestir(urunler)
    return depo_repo, depo_servisi


# Modül 1 ve Modül 2: Depo stok arayüzüne bağlı sipariş yaşam döngüsünü yürütür
def siparis_surecini_calistir(depo_repo):
    stok_arayuzu = FonksiyonStokArayuzu(
        depo_repo.stok_var_mi,
        depo_repo.stok_azalt,
        depo_repo.stok_artir,
    )
    siparis_servisi = SiparisServisi(SiparisVeriDeposu(), stok_arayuzu)

    s1 = siparis_servisi.siparis_olustur(
        "standart",
        "Ahmet Yılmaz",
        [{"stok_kodu": "SKU-KLV-01", "ad": "Kablosuz Klavye", "birim_fiyat": 650.0, "adet": 2}],
        siparis_tarihi="2026-12-09",
        teslimat_gunu=3,
        kargo_ucreti=29.9,
    )
    s2 = siparis_servisi.siparis_olustur(
        "hizli",
        "Elif Şahin",
        [{"stok_kodu": "SKU-AVZ-01", "ad": "Kristal Avize", "birim_fiyat": 2500.0, "adet": 1}],
        siparis_tarihi="2026-12-09",
        hizli_teslimat_ucreti=49.9,
        kargo_ucreti=0.0,
    )
    s3 = siparis_servisi.siparis_olustur(
        "kurumsal",
        "Mehmet Demir",
        [{"stok_kodu": "SKU-ILC-01", "ad": "Soğuk Zincir İlaç", "birim_fiyat": 1400.0, "adet": 3}],
        siparis_tarihi="2026-12-09",
        sirket_adi="Anadolu Medikal A.Ş.",
        indirim_orani=0.10,
        kargo_ucreti=0.0,
    )
    s4 = siparis_servisi.siparis_olustur(
        "standart",
        "Burak Can",
        [{"stok_kodu": "SKU-TEL-02", "ad": "Telefon Kılıfı", "birim_fiyat": 150.0, "adet": 4}],
        siparis_tarihi="2026-12-09",
    )

    for siparis in (s1, s2, s3, s4):
        siparis_servisi.siparisi_onayla(siparis.siparis_no)
        print(f"Sipariş Onaylandı -> {siparis.ozet_yaz()}")

    siparis_servisi.siparisi_paketle(s1.siparis_no)
    siparis_servisi.siparisi_paketle(s2.siparis_no)
    siparis_servisi.siparisi_paketle(s3.siparis_no)

    siparis_servisi.siparisi_iptal_et(s4.siparis_no)
    print(f"İptal Edilen Sipariş ({s4.siparis_no}) -> SKU-TEL-02 stoğu depoya iade edildi.")

    return siparis_servisi, (s1, s2, s3, s4)


# Modül 2 ve Modül 3: Paketlenen siparişler için uygun kargo türlerini oluşturur ve teslim eder
def kargo_surecini_calistir(siparisler):
    s1, s2, s3, _ = siparisler
    kargo_repo = KargoRepository()
    kargo_servisi = KargoServisi(kargo_repo)

    k1 = StandartKargo(
        "TRK-1001", s1.siparis_no, "BIREYSEL", "10000000146",
        "Ahmet Yılmaz", "Ankara", 2.5, 30, 20, 15, s1.toplam_hesapla(), "elektronik",
    )
    k2 = KirilganKargo(
        "TRK-1002", s2.siparis_no, "BIREYSEL", "10000000146",
        "Elif Şahin", "Antalya", 5.0, 35, 35, 30, s2.toplam_hesapla(), "aydinlatma",
        ozel_ambalaj_var=True,
    )
    k3 = SogukZincirKargo(
        "TRK-1003", s3.siparis_no, "KURUMSAL", "9876543210",
        "Mehmet Demir", "İzmir", 4.0, 30, 25, 25, s3.toplam_hesapla(), "ilac",
        sicaklik_c=4.0, termal_kutu_var=True, irsaliye_no="IRS-2026-01",
    )

    for kargo in (k1, k2, k3):
        kargo_servisi.kargo_kabul_et(kargo)
        print(f"Kargo Kabul -> {kargo.takip_no} | Sipariş: {kargo.siparis_no} | Ücret: {kargo.ucret_hesapla():.2f} TL")

    kargo_servisi.kurye_zimmetle(["TRK-1001", "TRK-1002", "TRK-1003"], "Murat Aydın")
    kargo_servisi.durum_guncelle("TRK-1001", "TESLIM_EDILDI", "Alıcıya teslim edildi")
    kargo_servisi.durum_guncelle("TRK-1002", "TESLIM_EDILDI", "Alıcıya teslim edildi")
    kargo_servisi.durum_guncelle("TRK-1003", "DAGITIMDA", "Soğuk zincir aracı dağıtıma çıktı")

    return kargo_servisi


# Modül 4 ve Modül 1: Teslim edilen siparişler için iade açar, onaylar ve sağlam ürünü depoya geri alır
def iade_surecini_calistir(siparisler, depo_servisi):
    s1, s2, _, _ = siparisler
    iade_servisi = IadeServisi(IadeDeposu())

    iade_hasarli = HasarliUrunIadesi(
        "https://ornek.com/avize-hasar.jpg", "yuksek", True,
        "IAD-1001", s2.siparis_no, "MUS-ELIF", s2.toplam_hesapla(),
        "Kargo kutusu ezilmiş, cam kırık", 2,
    )
    iade_tercih = MusteriTercihiIadesi(
        False, False, 29.9,
        "IAD-1002", s1.siparis_no, "MUS-AHMET", 650.0,
        "Fazla alınan 1 adet klavye iadesi", 3,
    )

    iade_servisi.iade_talebi_olustur(iade_hasarli)
    iade_servisi.iade_talebi_olustur(iade_tercih)

    iade_servisi.talebi_incelemeye_al("IAD-1001")
    onayli_hasar = iade_servisi.talebi_onayla("IAD-1001")
    print(f"İade Onaylandı (Hasarlı) -> {onayli_hasar.iade_id} | Geri Ödeme: {onayli_hasar.geri_odeme_tutari_hesapla():.2f} TL (Depoya geri alınmadı)")

    iade_servisi.talebi_incelemeye_al("IAD-1002")
    onayli_tercih = iade_servisi.talebi_onayla("IAD-1002")
    guncel_stok = depo_servisi.stoga_ekle("URN-101", 1)
    print(f"İade Onaylandı (Sağlam)  -> {onayli_tercih.iade_id} | Geri Ödeme: {onayli_tercih.geri_odeme_tutari_hesapla():.2f} TL | SKU-KLV-01 Yeni Stok: {guncel_stok}")

    return iade_servisi


# Dört modülün özel istisna sınıflarının hatalı senaryolarda sistemi koruduğunu gösterir
def moduller_arasi_hata_kontrolleri(depo_servisi, siparis_servisi, iade_servisi):
    try:
        hatali_urun = ColdChainItem("Süt", "URN-999", "SKU-SUT-99", "R1", "GENEL-A", "Gıda", 5, "in_stock", 4.0, "2027-01-15")
        depo_servisi.urunu_depoya_yerlestir(hatali_urun)
    except DepoHatasi as hata:
        print(f"[Modül 1 - {type(hata).__name__}] {hata}")

    try:
        siparis_servisi.siparis_olustur("standart", "Test", [{"stok_kodu": "SKU-KLV-01", "ad": "Klavye", "birim_fiyat": 650.0, "adet": 500}])
        son_siparis = siparis_servisi.musteriye_gore_listele("Test")[-1]
        siparis_servisi.siparisi_onayla(son_siparis.siparis_no)
    except ValueError as hata:
        print(f"[Modül 2 - {type(hata).__name__}] {hata}")

    try:
        StandartKargo("TRK-ERR", "SIP-ERR", "BIREYSEL", "10000000146", "Test", "Ankara", 40.0, 20, 20, 20, 100.0, "kitap")
    except KargoHatasi as hata:
        print(f"[Modül 3 - {type(hata).__name__}] {hata}")

    try:
        iade_servisi.talebi_onayla("IAD-9999")
    except IadeHatasi as hata:
        print(f"[Modül 4 - {type(hata).__name__}] {hata}")


# E-Ticaret Lojistik Yönetim Sisteminin tüm modüllerini uçtan uca çalıştırır
def main():
    baslik_yazdir("1. MODÜL 1 - DEPO YÖNETİMİ VE STOK HAZIRLIĞI")
    depo_repo, depo_servisi = depoyu_hazirla()
    print(depo_servisi.depo_genel_durum_metni())

    baslik_yazdir("2. MODÜL 2 - SİPARİŞ OLUŞTURMA, ONAYLAMA VE STOK SENKRONİZASYONU")
    siparis_servisi, siparisler = siparis_surecini_calistir(depo_repo)
    print(f"Sipariş Sonrası {depo_servisi.depo_genel_durum_metni()}")

    baslik_yazdir("3. MODÜL 3 - KARGO KABUL, ZİMMET VE TESLİMAT TAKİBİ")
    kargo_servisi = kargo_surecini_calistir(siparisler)
    print(kargo_servisi.genel_ozet_raporu())

    baslik_yazdir("4. MODÜL 4 - İADE TALEBİ, ONAY VE SAĞLAM STOK GERİ KABULÜ")
    iade_servisi = iade_surecini_calistir(siparisler, depo_servisi)
    iade_raporu = iade_servisi.iade_orani_raporu_uret(4)
    print(f"İade Oranı: %{iade_raporu['iade_orani_yuzde']} | Onaylanan Geri Ödeme: {iade_raporu['toplam_onaylanan_geri_odeme']} TL")

    baslik_yazdir("5. MODÜLLER ARASI HATA YÖNETİMİ KONTROLÜ")
    moduller_arasi_hata_kontrolleri(depo_servisi, siparis_servisi, iade_servisi)

    baslik_yazdir("6. SİSTEM GENELİ FİNAL DEPO DURUMU")
    print(depo_servisi.depo_genel_durum_metni())


if __name__ == "__main__":
    main()