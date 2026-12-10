from .exceptions import KargoHatasi
from .implementations import (
    EkspresKargo,
    KapidaOdemeliKargo,
    KirilganKargo,
    SogukZincirKargo,
    StandartKargo,
)
from .repository import KargoRepository
from .service import KargoServisi


def demo_calistir():
    print("=== KARGO MODÜLÜ ÇALIŞTIRMA DEMOSU ===")
    repo = KargoRepository()
    servis = KargoServisi(repo)

    k1 = StandartKargo(
        "TRK101", "SIP01", "BIREYSEL", "10000000146",
        "Ahmet Yılmaz", "Ankara", 4.0, 20, 20, 20, 800.0, "kitap", subeden_teslim=True
    )
    k2 = EkspresKargo(
        "TRK102", "SIP02", "KURUMSAL", "1234567890",
        "Zeynep Kaya", "İstanbul", 2.0, 20, 20, 15, 3000.0, "giyim", irsaliye_no="IRS202601"
    )
    k3 = SogukZincirKargo(
        "TRK103", "SIP03", "KURUMSAL", "9876543210",
        "Mehmet Demir", "İzmir", 6.0, 30, 30, 25, 4200.0, "ilac",
        sicaklik_c=4.0, termal_kutu_var=True, irsaliye_no="IRS202602"
    )
    k4 = KirilganKargo(
        "TRK104", "SIP04", "BIREYSEL", "10000000146",
        "Elif Şahin", "Antalya", 5.0, 30, 30, 30, 7500.0, "porselen", ozel_ambalaj_var=True
    )
    k5 = KapidaOdemeliKargo(
        "TRK105", "SIP05", "BIREYSEL", "10000000146",
        "Burak Can", "Çorum", 3.0, 20, 20, 20, 1200.0, "ayakkabi",
        tahsilat_tutari=1200.0
    )

    # Ekstra örnek gönderiler (Repository filtrelemeleri, hasar ve iade senaryoları için)
    k6 = StandartKargo(
        "TRK106", "SIP06", "BIREYSEL", "10000000146",
        "Ahmet Demir", "Ankara", 12.0, 30, 20, 20, 450.0, "kitap", subeden_teslim=False
    )
    k7 = EkspresKargo(
        "TRK107", "SIP07", "KURUMSAL", "1234567890",
        "Selin Ak", "Çorum", 9.0, 25, 25, 20, 6200.0, "elektronik", irsaliye_no="IRS202603"
    )

    for kargo in [k1, k2, k3, k4, k5, k6, k7]:
        servis.kargo_kabul_et(kargo)
        print(servis.kargo_etiketi_yazdir(kargo.takip_no))

    # Araç yükleme kapasite kontrolü
    print("\n--- Araç Kapasite Kontrolü ---")
    kapasite_bilgisi = servis.arac_kapasite_kontrol(["TRK101", "TRK105", "TRK106"], 50.0, 60.0)
    print("Araç Yükleme Uygun mu?:", kapasite_bilgisi)

    # Kurye zimmetleme ve kapıda ödeme tahsilatı
    servis.kurye_zimmetle(["TRK101", "TRK105"], "Murat Aydın")
    k5.tahsilati_tamamla()
    print("TRK105 Kapıda Tahsilat Durumu:", k5.tahsilat_yapildi)

    # Teslimat tamamlama
    servis.durum_guncelle("TRK101", "TESLIM_EDILDI", "Alıcıya teslim edildi")

    # Hasar tutanağı açma ve iade başlatma işlemleri
    print("\n--- Hasar ve İade İşlemleri ---")
    hasar_bilgisi = servis.hasar_tutanagi_ac("TRK107", "Taşıma esnasında dış kutu ezildi")
    print("Açılan Hasar Tutanağı:", hasar_bilgisi)

    servis.iade_baslat("TRK106", "Alıcı adreste bulunamadı")
    print("TRK106 Yeni Durum:", repo.bul("TRK106").durum)

    # Repository arama ve filtreleme örnekleri
    print("\n--- Depo (Repository) Sorgu Örnekleri ---")
    print("Ankara'ya Gidecek Kargo Sayısı:", repo.sehre_gore_say("Ankara"))
    print("Adında 'Ahmet' Geçen Kargolar:", len(repo.alici_adina_gore_ara("ahmet")))
    print("Kitap Kategorisindeki Kargolar:", len(repo.kategoriye_gore_getir("kitap")))
    print("5 kg - 15 kg Arası Kargolar:", len(repo.agirlik_araligina_gore_getir(5.0, 15.0)))
    print("Ortalama Teslimat Süresi (Saat):", servis.ortalama_teslimat_suresi())

    print("\n--- Hareket Geçmişi (TRK101) ---")
    for satir in repo.bul("TRK101").hareket_gecmisi():
        print(" ", satir)

    print("\n--- Tazminat Örneği (TRK104) ---")
    print("Hasar Tazminatı:", servis.tazminat_hesapla("TRK104", kayip_mi=False), "TL")
    print("Kayıp Tazminatı:", servis.tazminat_hesapla("TRK104", kayip_mi=True), "TL")

    print("\n--- Limit Aşımı Kontrolü ---")
    try:
        StandartKargo(
            "TRK999", "SIP99", "BIREYSEL", "10000000146",
            "Can Öz", "Samsun", 35.0, 20, 20, 20, 500.0, "kitap"
        )
    except KargoHatasi as hata:
        print("Yakalanan Hata:", hata)

    # Yasaklı ürün ve soğuk zincir kutu hatası örnekleri
    print("\n--- Yasaklı Ürün ve Paketleme Hata Kontrolleri ---")
    try:
        StandartKargo(
            "TRK998", "SIP98", "BIREYSEL", "10000000146",
            "Veli Can", "İzmir", 2.0, 10, 10, 10, 300.0, "patlayici"
        )
    except KargoHatasi as hata:
        print("Yasaklı Ürün Hatası:", hata)

    try:
        kutusuz = SogukZincirKargo(
            "TRK997", "SIP97", "KURUMSAL", "1234567890",
            "Eczane", "Ankara", 4.0, 20, 20, 20, 1000.0, "ilac",
            sicaklik_c=4.0, termal_kutu_var=False, irsaliye_no="IRS202699"
        )
        servis.kargo_kabul_et(kutusuz)
    except KargoHatasi as hata:
        print("Paketleme Hatası:", hata)

    print("\n--- Genel Rapor ---")
    print(servis.genel_ozet_raporu())


if __name__ == "__main__":
    demo_calistir()
