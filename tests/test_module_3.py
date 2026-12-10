import pytest
from app.modules.module_3.implementations import (
    StandartKargo,
    KapidaOdemeliKargo,
    EkspresKargo,
    SogukZincirKargo,
    KirilganKargo,
)
from app.modules.module_3.repository import KargoRepository
from app.modules.module_3.service import KargoServisi
from app.modules.module_3.exceptions import (
    KargoHatasi,
    DurumGecisHatasi,
    FizikselLimitHatasi,
    KayitBulunamadiHatasi,
    BelgeVeKimlikHatasi,
    MaliLimitHatasi,
    YetersizAmbalajHatasi,
    YasakliUrunHatasi,
)
def test_sinir_degerleri_ve_kapsulleme_detaylari():
    # Tam sınırda olan değerler hata vermemeli (30 kg, 40 desi, 120 cm, 10000 TL)
    sinir_kargo = StandartKargo(
        "TRK60", "SIP60", "BIREYSEL", "10000000146",
        "Mehmet Akif", "Samsun", 30.0, 120, 10, 10, 10000.0, "elektronik"
    )
    assert sinir_kargo.agirlik_kg == 30.0
    assert sinir_kargo.desi == 40.0
    assert sinir_kargo.beyan_degeri_tl == 10000.0

    # Uzunluk sınırı aşımı (121 cm -> FizikselLimitHatasi)
    uzunluk_hatasi = False
    try:
        StandartKargo(
            "TRK61", "SIP61", "BIREYSEL", "10000000146",
            "Mehmet Akif", "Samsun", 5.0, 121, 10, 10, 500.0, "kitap"
        )
    except FizikselLimitHatasi:
        uzunluk_hatasi = True
    assert uzunluk_hatasi == True

    # Negatif ağırlık ve sıfır boyut kontrolü
    negatif_hatasi = False
    try:
        sinir_kargo.olculeri_ayarla(-5.0, 10, 10, 10)
    except ValueError:
        negatif_hatasi = True
    assert negatif_hatasi == True

    sifir_boyut_hatasi = False
    try:
        sinir_kargo.olculeri_ayarla(5.0, 0, 10, 10)
    except ValueError:
        sifir_boyut_hatasi = True
    assert sifir_boyut_hatasi == True

    # Negatif beyan değeri kontrolü
    negatif_deger_hatasi = False
    try:
        sinir_kargo.beyan_degeri_tl = -100.0
    except ValueError:
        negatif_deger_hatasi = True
    assert negatif_deger_hatasi == True

    # Alıcı adı ve varış ili çok kısa girilirse hata vermeli
    kisa_ad_hatasi = False
    try:
        sinir_kargo.alici_ad = "Al"
    except ValueError:
        kisa_ad_hatasi = True
    assert kisa_ad_hatasi == True

    kisa_il_hatasi = False
    try:
        sinir_kargo.varis_ili = "A"
    except ValueError:
        kisa_il_hatasi = True
    assert kisa_il_hatasi == True

    # Geçersiz gönderici tipi ve hatalı VKN kontrolü
    tip_hatasi = False
    try:
        StandartKargo(
            "TRK62", "SIP62", "YABANCI", "1234567890",
            "John Doe", "İstanbul", 2.0, 10, 10, 10, 300.0, "kitap"
        )
    except KimlikBelgeHatasi:
        tip_hatasi = True
    assert tip_hatasi == True

    vkn_hatasi = False
    try:
        StandartKargo(
            "TRK63", "SIP63", "KURUMSAL", "12345",
            "Test A.Ş.", "İstanbul", 2.0, 10, 10, 10, 300.0, "kitap", irsaliye_no="IRS999999"
        )
    except KimlikBelgeHatasi:
        vkn_hatasi = True
    assert vkn_hatasi == True

    print("[BAŞARILI] Sınır değerleri ve kapsülleme detay testleri geçti.")


def test_tum_alt_siniflarin_ozel_kurallari():
    # 1. Ekspres Kargo içinde batarya yasak olmalı
    ekspres_batarya = EkspresKargo(
        "TRK70", "SIP70", "BIREYSEL", "10000000146",
        "Kemal Sunal", "İzmir", 2.0, 10, 10, 10, 900.0, "batarya"
    )
    batarya_hatasi = False
    try:
        ekspres_batarya.kabul_sartlarini_denetle()
    except PaketlemeHatasi:
        batarya_hatasi = True
    assert batarya_hatasi == True

    # 2. Soğuk Zincir termal kutu yoksa hata vermeli
    kutusuz_soguk = SogukZincirKargo(
        "TRK71", "SIP71", "KURUMSAL", "1234567890",
        "Şifa Eczanesi", "Ankara", 4.0, 20, 20, 20, 1500.0, "ilac",
        sicaklik_c=4.0, termal_kutu_var=False, irsaliye_no="IRS445566"
    )
    kutu_hatasi = False
    try:
        kutusuz_soguk.kabul_sartlarini_denetle()
    except PaketlemeHatasi:
        kutu_hatasi = True
    assert kutu_hatasi == True

    # 3. Soğuk Zincir sıcaklık aralığı dışında hata vermeli
    sicak_kargo = SogukZincirKargo(
        "TRK72", "SIP72", "KURUMSAL", "1234567890",
        "Şifa Eczanesi", "Ankara", 4.0, 20, 20, 20, 1500.0, "ilac",
        sicaklik_c=22.0, termal_kutu_var=True, irsaliye_no="IRS445567"
    )
    sicaklik_hatasi = False
    try:
        sicak_kargo.kabul_sartlarini_denetle()
    except PaketlemeHatasi:
        sicaklik_hatasi = True
    assert sicaklik_hatasi == True

    # 4. Kırılgan kargoda özel ambalaj yoksa hata vermeli
    ambalajsiz_cam = KirilganKargo(
        "TRK73", "SIP73", "BIREYSEL", "10000000146",
        "Ayşe Yılmaz", "Bursa", 3.0, 20, 20, 20, 2500.0, "cam", ozel_ambalaj_var=False
    )
    ambalaj_hatasi = False
    try:
        ambalajsiz_cam.kabul_sartlarini_denetle()
    except PaketlemeHatasi:
        ambalaj_hatasi = True
    assert ambalaj_hatasi == True

    # 5. Kapıda ödemeli kargoda tahsilat limit aşımı ve ödeme türü kontrolü
    yuksek_tahsilat = KapidaOdemeliKargo(
        "TRK74", "SIP74", "BIREYSEL", "10000000146",
        "Burak Öz", "Çorum", 2.0, 15, 15, 15, 6000.0, "telefon",
        tahsilat_tutari=6500.0, odeme_turu="NAKIT"
    )
    limit_hatasi = False
    try:
        yuksek_tahsilat.kabul_sartlarini_denetle()
    except KargoHatasi:
        limit_hatasi = True
    assert limit_hatasi == True

    yanlis_odeme = KapidaOdemeliKargo(
        "TRK75", "SIP75", "BIREYSEL", "10000000146",
        "Burak Öz", "Çorum", 2.0, 15, 15, 15, 1000.0, "ayakkabi",
        tahsilat_tutari=1000.0, odeme_turu="CEK_SENET"
    )
    odeme_hatasi = False
    try:
        yanlis_odeme.kabul_sartlarini_denetle()
    except KargoHatasi:
        odeme_hatasi = True
    assert odeme_hatasi == True

    # 6. Aynı gün kurye şehir dışı ve 15 kg üstü kontrolü
    sehir_disi_kurye = AyniGunKuryeKargo(
        "TRK76", "SIP76", "BIREYSEL", "10000000146",
        "Selin Kaya", "Ankara", 3.0, 15, 15, 10, 400.0, "cicek",
        cikis_ili="Çorum"
    )
    sehir_hatasi = False
    try:
        sehir_disi_kurye.kabul_sartlarini_denetle()
    except KargoHatasi:
        sehir_hatasi = True
    assert sehir_hatasi == True

    agir_kurye = AyniGunKuryeKargo(
        "TRK77", "SIP77", "BIREYSEL", "10000000146",
        "Selin Kaya", "Çorum", 18.0, 15, 15, 10, 400.0, "koli",
        cikis_ili="Çorum"
    )
    agirlik_kurye_hatasi = False
    try:
        agir_kurye.kabul_sartlarini_denetle()
    except KargoHatasi:
        agirlik_kurye_hatasi = True
    assert agirlik_kurye_hatasi == True

    print("[BAŞARILI] Tüm alt sınıfların özel hata kuralları testi geçti.")


def test_genisletilmis_repository_metotlari():
    repo = KargoRepository()

    k1 = StandartKargo(
        "TRK80", "SIP80", "BIREYSEL", "10000000146",
        "Ahmet Yılmaz", "Çorum", 3.0, 10, 10, 10, 400.0, "kitap"
    )
    k2 = EkspresKargo(
        "TRK81", "SIP80", "BIREYSEL", "10000000146",
        "Ahmet Can", "Çorum", 8.0, 20, 20, 20, 3500.0, "elektronik"
    )
    k3 = KirilganKargo(
        "TRK82", "SIP82", "KURUMSAL", "1234567890",
        "Zeynep Demir", "Antalya", 14.0, 25, 25, 25, 7000.0, "porselen",
        ozel_ambalaj_var=True, irsaliye_no="IRS889900"
    )

    repo.ekle(k1)
    repo.ekle(k2)
    repo.ekle(k3)

    # Aynı takip numarası tekrar eklenememeli
    tekrar_hatasi = False
    try:
        repo.ekle(k1)
    except KargoHatasi:
        tekrar_hatasi = True
    assert tekrar_hatasi == True

    # var_mi kontrolü
    assert repo.var_mi("trk80") == True
    assert repo.var_mi("TRK999") == False

    # Siparişe ve kimliğe göre arama
    assert len(repo.siparise_gore_getir("SIP80")) == 2
    assert len(repo.kimlige_gore_getir("10000000146")) == 2
    assert len(repo.kimlige_gore_getir("1234567890")) == 1

    # Kategoriye ve alıcı adına göre arama
    assert len(repo.kategoriye_gore_getir("KITAP")) == 1
    assert len(repo.alici_adina_gore_ara("ahmet")) == 2
    assert len(repo.alici_adina_gore_ara("zeynep")) == 1

    # Ağırlık aralığı ve yüksek değerli kargo filtreleri
    assert len(repo.agirlik_araligina_gore_getir(2.0, 10.0)) == 2
    assert len(repo.yuksek_degerli_kargolari_getir(3000.0)) == 2

    # Durum ve şehir sayım metotları
    assert repo.sehre_gore_say("çorum") == 2
    assert repo.sehre_gore_say("Antalya") == 1
    assert repo.duruma_gore_say("HAZIRLANIYOR") == 3

    # Tümünü temizle kontrolü
    repo.tumunu_temizle()
    assert repo.kayit_sayisi() == 0

    print("[BAŞARILI] Genişletilmiş repository sorgu ve sayım testleri geçti.")


def test_kapida_odeme_tahsilat_ve_hareket_gecmisi():
    repo = KargoRepository()
    servis = KargoServisi(repo)

    kapida = KapidaOdemeliKargo(
        "TRK90", "SIP90", "BIREYSEL", "10000000146",
        "Mustafa Kaya", "Trabzon", 4.0, 20, 20, 20, 1250.0, "giyim",
        tahsilat_tutari=1250.0, odeme_turu="KREDI_KARTI"
    )
    servis.kargo_kabul_et(kapida)

    # Dağıtıma çıkmadan tahsilat yapılamamalı
    erken_tahsilat_hatasi = False
    try:
        kapida.tahsilati_tamamla()
    except KargoHatasi:
        erken_tahsilat_hatasi = True
    assert erken_tahsilat_hatasi == True

    # Kurye zimmetle dağıtıma çıkar ve tahsilatı tamamla
    servis.kurye_zimmetle(["TRK90"], "Emre Kurye")
    kapida.tahsilati_tamamla()
    assert kapida.tahsilat_yapildi == True

    # Hareket geçmişinde kayıtların oluştuğunu kontrol et
    gecmis = kapida.hareket_gecmisi()
    assert len(gecmis) >= 4

    print("[BAŞARILI] Kapıda ödeme tahsilat ve hareket geçmişi testleri geçti.")


def test_servis_hasar_iade_ve_raporlama_detay():
    repo = KargoRepository()
    servis = KargoServisi(repo)

    k1 = StandartKargo(
        "TRK95", "SIP95", "BIREYSEL", "10000000146",
        "Deniz Yıldız", "Samsun", 5.0, 20, 20, 20, 1000.0, "kitap"
    )
    k2 = EkspresKargo(
        "TRK96", "SIP96", "BIREYSEL", "10000000146",
        "Deniz Yıldız", "Ankara", 3.0, 15, 15, 15, 6000.0, "saat"
    )
    servis.kargo_kabul_et(k1)
    servis.kargo_kabul_et(k2)

    # Ortalama teslimat süresi (72 + 24) / 2 = 48.0
    assert servis.ortalama_teslimat_suresi() == 48.0

    # Hasar tutanağı açma ve tazminat kontrolü
    hasar_sonuc = servis.hasar_tutanagi_ac("TRK96", "Taşıma sırasında kutu ezildi")
    assert hasar_sonuc["tazminat_tl"] == 2500.0
    assert repo.bul("TRK96").durum == "HASARLI"

    # İade başlatma kontrolü
    servis.iade_baslat("TRK95", "Alıcı adreste bulunamadı")
    assert repo.bul("TRK95").durum == "IADE"

    # Etiket yazdırma ve genel özet raporu
    etiket = servis.kargo_etiketi_yazdir("TRK95")
    assert "TRK95" in etiket

    ozet = servis.genel_ozet_raporu()
    assert ozet["toplam_kargo"] == 2
    assert ozet["hasarli"] == 1
    assert ozet["iade_edilen"] == 1
    assert ozet["toplam_gelir_tl"] > 0

    print("[BAŞARILI] Servis hasar, iade ve genel özet raporu testleri geçti.")
