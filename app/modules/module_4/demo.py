from app.modules.module_4.exceptions import (
    GecersizDurumGecisiHatasi,
    GecersizIadeVerisiHatasi,
    IadeBulunamadiHatasi,
    IadeHatasi,
    IadeUygunlukHatasi,
    MukerrerIadeHatasi,
    IadeSuresiAsimiHatasi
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


# Bölüm başlıklarını konsolda okunabilir biçimde yazdırır.
def baslik_yazdir(baslik):
    print("\n" + "=" * 60)
    print(baslik)
    print("=" * 60)


# Beş farklı alt sınıftan örnek iade talepleri oluşturup servise kaydeder.
def ornek_talepleri_olustur(servis):
    talepler = [
        HasarliUrunIadesi("https://ornek.com/hasar1.jpg", "yuksek", True, "IAD-101", "SIP-1001", "MUS-01", 1200.0, "Kargo kutusu ezilmiş", 3),
        YanlisUrunIadesi("Kablosuz Kulaklık", "Bluetooth Hoparlör", False, "IAD-102", "SIP-1002", "MUS-01", 850.0, "Yanlış ürün gönderildi", 2),
        MusteriTercihiIadesi(False, False, 75.0, "IAD-103", "SIP-1003", "MUS-02", 600.0, "Bedeni uymadı", 5),
        EksikUrunIadesi(4, 3, "IAD-104", "SIP-1004", "MUS-02", 1000.0, "Paketten eksik ürün çıktı", 1),
        GarantiKapsamiIadesi("Batarya şarj olmuyor", True, 24, "IAD-105", "SIP-1005", "MUS-03", 3200.0, "Ürün arızalı çıktı", 10),
        HasarliUrunIadesi("https://ornek.com/hasar2.jpg", "yuksek", False, "IAD-106", "SIP-1006", "MUS-03", 950.0, "Kargo kutusu ezilmiş", 4),
        MusteriTercihiIadesi(False, False, 50.0, "IAD-107", "SIP-1007", "MUS-01", 400.0, "Vazgeçtim", 2),
    ]
    for talep in talepler:
        servis.iade_talebi_olustur(talep)
        print(f"Oluşturuldu -> {talep}")
    return talepler


# Çok biçimlilik örneği 1: Farklı iade türlerinde ortak geri ödeme hesabını gösterir.
def cok_bicimlilik_geri_odeme_goster(talepler):
    baslik_yazdir("COK BICIMLILIK ORNEGI 1: TURE GORE GERI ODEME HESABI")
    toplam_beklenen = 0.0
    for talep in talepler:
        geri_odeme = talep.geri_odeme_tutari_hesapla()
        toplam_beklenen += geri_odeme
        print(f"{talep.iade_id} | Tür: {talep.iade_turu_getir():<15} | Tutar: {talep.tutar:>7.2f} TL | Geri Ödeme: {geri_odeme:>7.2f} TL")
    print(f"Toplam Potansiyel Geri Ödeme: {round(toplam_beklenen, 2)} TL")


# Çok biçimlilik örneği 2: Farklı iade türlerinde ortak uygunluk denetimini gösterir.
def cok_bicimlilik_uygunluk_goster(talepler):
    baslik_yazdir("COK BICIMLILIK ORNEGI 2: TURE GORE UYGUNLUK DENETIMI")
    uygun_sayisi = 0
    uygunsuz_sayisi = 0
    for talep in talepler:
        uygun_mu = talep.uygunluk_dogrula()
        etiket = "UYGUN" if uygun_mu else "UYGUN DEGIL"
        if uygun_mu:
            uygun_sayisi += 1
        else:
            uygunsuz_sayisi += 1
        print(f"{talep.iade_id} | Tür: {talep.iade_turu_getir():<15} | Sonuç: {etiket}")
    print(f"Özet -> Uygun: {uygun_sayisi}, Uygun Değil: {uygunsuz_sayisi}")


# İnceleme, onay, red, iptal ve durum geçmişi akışını çalıştırır.
def surec_ve_durum_gecislerini_goster(servis):
    baslik_yazdir("DURUM GECISLERI VE SUREC YONETIMI")
    servis.talebi_incelemeye_al("IAD-101")
    onaylanan = servis.talebi_onayla("IAD-101")
    print(f"Onaylandı -> {onaylanan}")

    servis.talebi_incelemeye_al("IAD-103")
    servis.talebi_onayla("IAD-103")
    servis.talebi_onayla("IAD-104")
    servis.talebi_onayla("IAD-105")

    servis.talebi_incelemeye_al("IAD-106")
    reddedilen = servis.talebi_reddet("IAD-106", "Yüksek hasarda kargo hasar tutanağı eksik.")
    print(f"Reddedildi -> {reddedilen} | Not: {reddedilen.red_notu}")

    iptal_sonucu = servis.talebi_iptal_et("IAD-107")
    print(f"İptal Edildi (IAD-107) -> {iptal_sonucu}")

    print("\nIAD-101 Durum Geçmişi:")
    for adim in onaylanan.durum_gecmisi:
        print(f"  {adim['onceki_durum']} -> {adim['yeni_durum']} | {adim['aciklama']}")


# Hatalı senaryoların özel istisnalarla çökmeden yakalandığını gösterir.
def hata_yonetimini_goster(servis):
    baslik_yazdir("HATA YONETIMI SENARYOLARI")

    try:
        gec_talep = MusteriTercihiIadesi(False, False, 50.0, "IAD-201", "SIP-2001", "MUS-04", 300.0, "Geç iade", 20)
        servis.iade_talebi_olustur(gec_talep)
    except IadeSuresiAsimiHatasi as hata:
        print(f"Yakalandı (Süre Aşımı) -> {hata}")

    try:
        mukerrer = YanlisUrunIadesi("A", "B", False, "IAD-202", "SIP-1001", "MUS-01", 500.0, "Tekrar", 2)
        servis.iade_talebi_olustur(mukerrer)
    except MukerrerIadeHatasi as hata:
        print(f"Yakalandı (Mükerrer Sipariş) -> {hata}")

    try:
        servis.talebi_onayla("IAD-106")
    except GecersizDurumGecisiHatasi as hata:
        print(f"Yakalandı (Reddedileni Onaylama) -> {hata}")

    try:
        servis.talebi_iptal_et("IAD-101")
    except IadeUygunlukHatasi as hata:
        print(f"Yakalandı (Onaylıyı İptal) -> {hata}")

    try:
        servis.talebi_onayla("IAD-999")
    except IadeBulunamadiHatasi as hata:
        print(f"Yakalandı (Kayıt Yok) -> {hata}")

    try:
        MusteriTercihiIadesi(False, False, -10.0, "IAD-203", "SIP-2003", "MUS-05", 200.0, "Hatalı kesinti", 1)
    except GecersizIadeVerisiHatasi as hata:
        print(f"Yakalandı (Geçersiz Veri) -> {hata}")


# Filtreleme, müşteri özeti, sebep sayımı ve iade oranı raporunu yazdırır.
def filtreleme_ve_raporlari_goster(servis, depo):
    baslik_yazdir("FILTRELEME VE RAPORLAMA")

    onayli_yuksek = servis.filtreli_listele(durum="ONAYLANDI", tutar=1000)
    print(f"1000 TL ve üzeri onaylı talepler ({len(onayli_yuksek)} adet):")
    for talep in onayli_yuksek:
        print(f"  - {talep}")

    ezilmis = servis.nedene_gore_listele("ezilmiş")
    print(f"\n'ezilmiş' sebebini içeren talepler: {len(ezilmis)} adet")

    print("\nNedene Göre Sayım:")
    for sebep, adet in servis.nedene_gore_sayim_yap().items():
        print(f"  - {sebep}: {adet}")

    musteri_ozet = servis.musteri_ozeti_getir("MUS-01")
    print(f"\nMUS-01 Özeti: {musteri_ozet}")

    rapor = servis.iade_orani_raporu_uret(50)
    print("\nGenel İade Oranı Raporu (50 sipariş üzerinden):")
    print(f"  Toplam İade Talebi        : {rapor['toplam_iade_talebi']}")
    print(f"  İade Oranı                : %{rapor['iade_orani_yuzde']}")
    print(f"  Durum Dağılımı            : {rapor['durum_dagilimi']}")
    print(f"  Tür Dağılımı              : {rapor['tur_dagilimi']}")
    print(f"  Onaylanan Toplam Ödeme    : {rapor['toplam_onaylanan_geri_odeme']} TL")
    print(f"  Depo İşlem Geçmişi Kaydı  : {len(depo.islem_gecmisini_getir())} işlem")


# Modül 4 demo senaryosunu baştan sona çalıştırır.
def demoyu_calistir():
    depo = IadeDeposu()
    servis = IadeServisi(depo)
    try:
        baslik_yazdir("MODUL 4: IADE YONETIMI DEMO SENARYOSU")
        talepler = ornek_talepleri_olustur(servis)
        cok_bicimlilik_geri_odeme_goster(talepler)
        cok_bicimlilik_uygunluk_goster(talepler)
        surec_ve_durum_gecislerini_goster(servis)
        hata_yonetimini_goster(servis)
        filtreleme_ve_raporlari_goster(servis, depo)
    except IadeHatasi as hata:
        print(f"Beklenmeyen iade hatası: {hata}")


if __name__ == "__main__":
    demoyu_calistir()