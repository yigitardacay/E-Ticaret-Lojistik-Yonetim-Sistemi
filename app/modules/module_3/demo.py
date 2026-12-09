from .exceptions import KargoHatasi
from .implementations import (EkspresKargo,KapidaOdemeliKargo,KirilganKargo,SogukZincirKargo,StandartKargo,)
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

    for kargo in [k1, k2, k3, k4, k5]:
        servis.kargo_kabul_et(kargo)
        print(servis.kargo_etiketi_yazdir(kargo.takip_no))

    servis.kurye_zimmetle(["TRK101", "TRK105"], "Murat Aydın")
    servis.durum_guncelle("TRK101", "TESLIM_EDILDI", "Alıcıya teslim edildi")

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

    print("\n--- Genel Rapor ---")
    print(servis.genel_ozet_raporu())


if __name__ == "__main__":
    demo_calistir()