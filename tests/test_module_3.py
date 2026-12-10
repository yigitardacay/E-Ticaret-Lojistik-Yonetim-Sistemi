import os
import sys

# Doğrudan çalıştırıldığında proje ana klasörünü bulması için
PROJE_KOKU = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJE_KOKU not in sys.path:
    sys.path.insert(0, PROJE_KOKU)

from app.modules.module_3.base import Gonderi
from app.modules.module_3.constants import TasimaLimitleri
from app.modules.module_3.exceptions import (
    BelgeVeKimlikHatasi,
    DurumGecisHatasi,
    FizikselLimitHatasi,
    KargoHatasi,
    KayitBulunamadiHatasi,
    MaliLimitHatasi,
    YasakliUrunHatasi,
)
from app.modules.module_3.implementations import (
    EkspresKargo,
    KapidaOdemeliKargo,
    KirilganKargo,
    SogukZincirKargo,
    StandartKargo,
)
from app.modules.module_3.repository import KargoRepository
from app.modules.module_3.service import KargoServisi


def test_sabitler_ve_istisna_hiyerarsisi():
    assert TasimaLimitleri.MAKS_AGIRLIK_KG == 30.0
    assert TasimaLimitleri.MAKS_DESI == 40.0
    assert TasimaLimitleri.MAKS_UZUNLUK_CM == 120.0
    assert TasimaLimitleri.MAX_BEYAN_DEGERI_TL == 10000.0
    assert TasimaLimitleri.AZAMI_HASAR_TAZMINAT_TL == 2500.0
    assert TasimaLimitleri.AZAMI_KAYIP_TAZMINAT_TL == 5000.0
    assert "patlayici" in TasimaLimitleri.Yasakli_Urunler
    assert "ambalajsiz_cam" in TasimaLimitleri.FERAGAT_GEREKTIRENLER

    # Özel istisna sınıflarının KargoHatasi ve ValueError miras aldığını doğrula
    hata = FizikselLimitHatasi("Limit aşıldı", "TRK01")
    assert isinstance(hata, KargoHatasi)
    assert isinstance(hata, ValueError)
    assert "[TRK01]" in str(hata)


def test_soyut_sinif_ve_statik_metotlar():
    # Gonderi soyut sınıfından doğrudan nesne üretilememeli (TypeError)
    soyut_engeli = False
    try:
        Gonderi(
            "TRK01", "SIP01", "BIREYSEL", "10000000146",
            "Ali Yılmaz", "Ankara", 2.0, 10, 10, 10, 200.0, "kitap"
        )
    except TypeError:
        soyut_engeli = True
    assert soyut_engeli == True

    # Desi hesaplama (@staticmethod)
    assert Gonderi.desi_hesapla(30, 40, 25) == 10.0
    assert Gonderi.desi_hesapla(10, 10, 10) == 0.33

    # TCKN algoritma doğrulaması (@staticmethod)
    assert Gonderi.tckn_dogrula("10000000146") == True
    assert Gonderi.tckn_dogrula("12345678901") == False
    assert Gonderi.tckn_dogrula("01234567890") == False
    assert Gonderi.tckn_dogrula("12345") == False


def test_fiziksel_limitler_ve_kapsulleme():
    # Tam sınır değerleri (30 kg, 40 desi, 120 cm, 10000 TL) kabul edilmeli
    sinir_kargo = StandartKargo(
        "  trk10 ", " sip10 ", "bireysel", "10000000146",
        "  Ahmet Kaya ", "samsun", 30.0, 120, 50, 20, 10000.0, "KITAP"
    )
    assert sinir_kargo.takip_no == "TRK10"
    assert sinir_kargo.siparis_no == "SIP10"
    assert sinir_kargo.agirlik_kg == 30.0
    assert sinir_kargo.desi == 40.0
    assert sinir_kargo.ucretlendirme_birimi == 40.0
    assert sinir_kargo.beyan_degeri_tl == 10000.0
    assert sinir_kargo.icerik_kategorisi == "kitap"

    # 30 kg ağırlık sınırı aşımı
    agirlik_hatasi = False
    try:
        StandartKargo(
            "TRK11", "SIP11", "BIREYSEL", "10000000146",
            "Ahmet Kaya", "Samsun", 30.1, 10, 10, 10, 500.0, "kitap"
        )
    except FizikselLimitHatasi:
        agirlik_hatasi = True
    assert agirlik_hatasi == True

    # 40 desi hacim sınırı aşımı (50 * 50 * 50 / 3000 = 41.67)
    desi_hatasi = False
    try:
        StandartKargo(
            "TRK12", "SIP12", "BIREYSEL", "10000000146",
            "Ahmet Kaya", "Samsun", 5.0, 50, 50, 50, 500.0, "kitap"
        )
    except FizikselLimitHatasi:
        desi_hatasi = True
    assert desi_hatasi == True

    # 120 cm uzunluk sınırı aşımı
    uzunluk_hatasi = False
    try:
        StandartKargo(
            "TRK13", "SIP13", "BIREYSEL", "10000000146",
            "Ahmet Kaya", "Samsun", 5.0, 121, 10, 10, 500.0, "kitap"
        )
    except FizikselLimitHatasi:
        uzunluk_hatasi = True
    assert uzunluk_hatasi == True

    # Sıfır veya negatif ölçü hatası (ValueError)
    sifir_hatasi = False
    try:
        sinir_kargo.olculeri_ayarla(0, 10, 10, 10)
    except ValueError:
        sifir_hatasi = True
    assert sifir_hatasi == True

    # Sayısal olmayan veya bool tip hatası (TypeError)
    tip_hatasi = False
    try:
        sinir_kargo.olculeri_ayarla(True, 10, 10, 10)
    except TypeError:
        tip_hatasi = True
    assert tip_hatasi == True


def test_mali_yasakli_ve_kimlik_belge_dogrulamalari():
    # Negatif beyan değeri -> MaliLimitHatasi
    negatif_beyan = False
    try:
        StandartKargo(
            "TRK20", "SIP20", "BIREYSEL", "10000000146",
            "Elif Şahin", "Ankara", 2.0, 10, 10, 10, -10.0, "kitap"
        )
    except MaliLimitHatasi:
        negatif_beyan = True
    assert negatif_beyan == True

    # 10.000 TL üstü beyan değeri -> ValueError
    ust_beyan = False
    try:
        StandartKargo(
            "TRK21", "SIP21", "BIREYSEL", "10000000146",
            "Elif Şahin", "Ankara", 2.0, 10, 10, 10, 10001.0, "kitap"
        )
    except ValueError:
        ust_beyan = True
    assert ust_beyan == True

    # Yasaklı ürün engeli -> YasakliUrunHatasi
    yasakli_hata = False
    try:
        StandartKargo(
            "TRK22", "SIP22", "BIREYSEL", "10000000146",
            "Elif Şahin", "Ankara", 2.0, 10, 10, 10, 300.0, "patlayici"
        )
    except YasakliUrunHatasi:
        yasakli_hata = True
    assert yasakli_hata == True

    # Bireysel gönderide geçersiz TCKN -> BelgeVeKimlikHatasi
    tckn_hata = False
    try:
        StandartKargo(
            "TRK23", "SIP23", "BIREYSEL", "11111111111",
            "Elif Şahin", "Ankara", 2.0, 10, 10, 10, 300.0, "kitap"
        )
    except BelgeVeKimlikHatasi:
        tckn_hata = True
    assert tckn_hata == True

    # Kurumsal gönderide geçersiz VKN -> BelgeVeKimlikHatasi
    vkn_hata = False
    try:
        StandartKargo(
            "TRK24", "SIP24", "KURUMSAL", "12345",
            "Firma A", "İstanbul", 2.0, 10, 10, 10, 300.0, "kitap", irsaliye_no="IRS202601"
        )
    except BelgeVeKimlikHatasi:
        vkn_hata = True
    assert vkn_hata == True

    # Kurumsal gönderide eksik irsaliye no -> BelgeVeKimlikHatasi
    irsaliye_hata = False
    try:
        StandartKargo(
            "TRK25", "SIP25", "KURUMSAL", "1234567890",
            "Firma B", "İstanbul", 2.0, 10, 10, 10, 300.0, "kitap", irsaliye_no="IRS1"
        )
    except BelgeVeKimlikHatasi:
        irsaliye_hata = True
    assert irsaliye_hata == True

    # Geçersiz gönderici tipi -> BelgeVeKimlikHatasi
    tip_hata = False
    try:
        StandartKargo(
            "TRK26", "SIP26", "YABANCI", "1234567890",
            "John", "İzmir", 2.0, 10, 10, 10, 300.0, "kitap"
        )
    except BelgeVeKimlikHatasi:
        tip_hata = True
    assert tip_hata == True


def test_bes_alt_sinif_cok_bicimlilik():
    # 1. StandartKargo (%15 şubeden teslim indirimi ve feragatname kuralı)
    k_std = StandartKargo(
        "TRK30", "SIP30", "BIREYSEL", "10000000146",
        "Veli Can", "Ankara", 10.0, 10, 10, 10, 500.0, "kitap", subeden_teslim=True
    )
    assert k_std.ucret_hesapla() == 110.5
    assert k_std.teslimat_suresi_saat() == 72

    k_feragat = StandartKargo(
        "TRK31", "SIP31", "BIREYSEL", "10000000146",
        "Veli Can", "Ankara", 2.0, 10, 10, 10, 300.0, "ambalajsiz_cam"
    )
    feragat_hata = False
    try:
        k_feragat.kabul_sartlarini_denetle()
    except KargoHatasi:
        feragat_hata = True
    assert feragat_hata == True
    k_feragat.feragatname_onayla()
    assert k_feragat.kabul_sartlarini_denetle() == True

    # 2. KapidaOdemeliKargo (25 TL tahsilat bedeli ve 5000 TL sınırı)
    k_kapida = KapidaOdemeliKargo(
        "TRK32", "SIP32", "BIREYSEL", "10000000146",
        "Burak Can", "Çorum", 4.0, 20, 20, 20, 1200.0, "ayakkabi",
        tahsilat_tutari=1200.0
    )
    assert k_kapida.ucret_hesapla() == 121.0
    assert k_kapida.kabul_sartlarini_denetle() == True

    k_kapida_asim = KapidaOdemeliKargo(
        "TRK33", "SIP33", "BIREYSEL", "10000000146",
        "Burak Can", "Çorum", 4.0, 20, 20, 20, 6000.0, "telefon",
        tahsilat_tutari=5500.0
    )
    kapida_hata = False
    try:
        k_kapida_asim.kabul_sartlarini_denetle()
    except KargoHatasi:
        kapida_hata = True
    assert kapida_hata == True

    # 3. EkspresKargo (1.25 hız katsayısı ve batarya yasağı)
    k_ekspres = EkspresKargo(
        "TRK34", "SIP34", "KURUMSAL", "1234567890",
        "Zeynep Kaya", "İstanbul", 5.0, 10, 10, 10, 1000.0, "giyim", irsaliye_no="IRS202605"
    )
    assert k_ekspres.ucret_hesapla() == 237.5
    assert k_ekspres.teslimat_suresi_saat() == 24

    k_batarya = EkspresKargo(
        "TRK35", "SIP35", "BIREYSEL", "10000000146",
        "Zeynep Kaya", "İstanbul", 2.0, 10, 10, 10, 1000.0, "batarya"
    )
    batarya_hata = False
    try:
        k_batarya.kabul_sartlarini_denetle()
    except KargoHatasi:
        batarya_hata = True
    assert batarya_hata == True

    # 4. SogukZincirKargo (donmuş <= 0 derece 65 TL, serin > 0 derece 35 TL ve termal kutu şartı)
    k_donmus = SogukZincirKargo(
        "TRK36", "SIP36", "KURUMSAL", "9876543210",
        "Mehmet Demir", "İzmir", 5.0, 20, 20, 20, 2000.0, "ilac",
        sicaklik_c=-10.0, termal_kutu_var=True, irsaliye_no="IRS202606"
    )
    assert k_donmus.ucret_hesapla() == 275.0
    assert k_donmus.teslimat_suresi_saat() == 36

    k_serin = SogukZincirKargo(
        "TRK36B", "SIP36B", "KURUMSAL", "9876543210",
        "Mehmet Demir", "İzmir", 5.0, 20, 20, 20, 2000.0, "ilac",
        sicaklik_c=4.0, termal_kutu_var=True, irsaliye_no="IRS202606"
    )
    assert k_serin.ucret_hesapla() == 245.0

    k_kutusuz = SogukZincirKargo(
        "TRK37", "SIP37", "KURUMSAL", "9876543210",
        "Mehmet Demir", "İzmir", 5.0, 20, 20, 20, 2000.0, "ilac",
        sicaklik_c=4.0, termal_kutu_var=False, irsaliye_no="IRS202607"
    )
    kutu_hata = False
    try:
        k_kutusuz.kabul_sartlarini_denetle()
    except KargoHatasi:
        kutu_hata = True
    assert kutu_hata == True

    # 5. KirilganKargo (%2 sigorta primi ve özel ambalaj şartı)
    k_kirilgan = KirilganKargo(
        "TRK38", "SIP38", "BIREYSEL", "10000000146",
        "Elif Şahin", "Antalya", 5.0, 20, 20, 20, 5000.0, "porselen", ozel_ambalaj_var=True
    )
    assert k_kirilgan.ucret_hesapla() == 255.0
    assert k_kirilgan.teslimat_suresi_saat() == 48

    k_ambalajsiz = KirilganKargo(
        "TRK39", "SIP39", "BIREYSEL", "10000000146",
        "Elif Şahin", "Antalya", 5.0, 20, 20, 20, 5000.0, "porselen", ozel_ambalaj_var=False
    )
    ambalaj_hata = False
    try:
        k_ambalajsiz.kabul_sartlarini_denetle()
    except KargoHatasi:
        ambalaj_hata = True
    assert ambalaj_hata == True


def test_repository_sorgu_ve_filtreleme():
    repo = KargoRepository()

    k1 = StandartKargo(
        "TRK50", "SIP50", "BIREYSEL", "10000000146",
        "Ahmet Yılmaz", "Çorum", 4.0, 10, 10, 10, 800.0, "kitap"
    )
    k2 = EkspresKargo(
        "TRK51", "SIP50", "BIREYSEL", "10000000146",
        "Ahmet Can", "Çorum", 10.0, 20, 20, 20, 4500.0, "elektronik"
    )
    k3 = KirilganKargo(
        "TRK52", "SIP52", "KURUMSAL", "1234567890",
        "Zeynep Demir", "Antalya", 16.0, 25, 25, 25, 7500.0, "porselen",
        ozel_ambalaj_var=True, irsaliye_no="IRS889900"
    )

    repo.ekle(k1)
    repo.ekle(k2)
    repo.ekle(k3)

    # Mükerrer takip numarası engeli
    tekrar_hata = False
    try:
        repo.ekle(k1)
    except KargoHatasi:
        tekrar_hata = True
    assert tekrar_hata == True

    assert repo.var_mi("trk50") == True
    assert repo.var_mi("TRK999") == False
    assert repo.kayit_sayisi() == 3

    # Çoklu filtre ve sayım metotları
    assert len(repo.siparise_gore_getir("SIP50")) == 2
    assert len(repo.kimlige_gore_getir("10000000146")) == 2
    assert len(repo.ture_gore_getir("StandartKargo")) == 1
    assert len(repo.kategoriye_gore_getir("KITAP")) == 1
    assert len(repo.alici_adina_gore_ara("ahmet")) == 2
    assert len(repo.sehre_gore_getir("çorum")) == 2
    assert repo.sehre_gore_say("Antalya") == 1
    assert repo.duruma_gore_say("HAZIRLANIYOR") == 3
    assert len(repo.agirlik_araligina_gore_getir(5.0, 20.0)) == 2
    assert len(repo.yuksek_degerli_kargolari_getir(4000.0)) == 2

    # Silme ve temizleme
    repo.sil("TRK52")
    assert repo.kayit_sayisi() == 2

    bulunamadi = False
    try:
        repo.bul("TRK52")
    except KayitBulunamadiHatasi:
        bulunamadi = True
    assert bulunamadi == True

    repo.tumunu_temizle()
    assert repo.kayit_sayisi() == 0


def test_servis_operasyonlari_ve_raporlama():
    repo = KargoRepository()
    servis = KargoServisi(repo)

    k1 = StandartKargo(
        "TRK70", "SIP70", "BIREYSEL", "10000000146",
        "Deniz Yıldız", "Samsun", 5.0, 20, 20, 20, 1000.0, "kitap"
    )
    k2 = EkspresKargo(
        "TRK71", "SIP71", "BIREYSEL", "10000000146",
        "Deniz Yıldız", "Ankara", 3.0, 15, 15, 15, 6000.0, "saat"
    )

    servis.kargo_kabul_et(k1)
    servis.kargo_kabul_et(k2)
    assert repo.bul("TRK70").durum == "SUBEDE_KABUL"

    # Çok biçimli toplam ücret ve ortalama teslimat süresi
    assert servis.toplam_ucret_hesapla() == round(k1.ucret_hesapla() + k2.ucret_hesapla(), 2)
    assert servis.ortalama_teslimat_suresi() == 48.0

    # Araç kapasite kontrolü
    kapasite_uygun = servis.arac_kapasite_kontrol(["TRK70", "TRK71"], 20.0, 30.0)
    assert kapasite_uygun["uygun"] == True
    assert kapasite_uygun["toplam_kg"] == 8.0

    kapasite_asim = servis.arac_kapasite_kontrol(["TRK70", "TRK71"], 6.0, 30.0)
    assert kapasite_asim["uygun"] == False

    # Kurye zimmetleme ve teslimat süreci
    zimmetlenenler = servis.kurye_zimmetle(["TRK70", "TRK71"], "Murat Aydın")
    assert len(zimmetlenenler) == 2
    assert repo.bul("TRK70").durum == "AKTARMADA"

    servis.durum_guncelle("TRK70", "DAGITIMDA", "Dağıtıma çıktı")
    servis.durum_guncelle("TRK70", "TESLIM_EDILDI", "Alıcıya teslim edildi")
    assert len(repo.bul("TRK70").hareket_gecmisi()) >= 5

    # Teslim edilmiş kargoda durum kilidi ve hasar tutanağı engeli
    durum_kilidi = False
    try:
        servis.durum_guncelle("TRK70", "IADE")
    except DurumGecisHatasi:
        durum_kilidi = True
    assert durum_kilidi == True

    teslim_hasar_engeli = False
    try:
        servis.hasar_tutanagi_ac("TRK70", "Geçersiz hasar bildirimi")
    except DurumGecisHatasi:
        teslim_hasar_engeli = True
    assert teslim_hasar_engeli == True

    # Tazminat üst sınırları (2500 TL hasar / 5000 TL kayıp)
    assert servis.tazminat_hesapla("TRK70", kayip_mi=False) == 1000.0
    assert servis.tazminat_hesapla("TRK71", kayip_mi=False) == 2500.0
    assert servis.tazminat_hesapla("TRK71", kayip_mi=True) == 5000.0

    # Hasar tutanağı açma ve iade başlatma
    tutanak = servis.hasar_tutanagi_ac("TRK71", "Taşıma sırasında kutu ezildi")
    assert tutanak["tazminat_tl"] == 2500.0
    assert repo.bul("TRK71").durum == "HASARLI"

    servis.iade_baslat("TRK71", "Hasarlı kargo göndericiye iade")
    assert repo.bul("TRK71").durum == "IADE"

    # Etiket yazdırma ve genel özet raporu
    etiket = servis.kargo_etiketi_yazdir("TRK70")
    assert "TRK70" in etiket

    ozet = servis.genel_ozet_raporu()
    assert ozet["toplam_kargo"] == 2
    assert ozet["teslim_edilen"] == 1
    assert ozet["iade_edilen"] == 1
    assert ozet["toplam_gelir_tl"] > 0


if __name__ == "__main__":
    test_sabitler_ve_istisna_hiyerarsisi()
    test_soyut_sinif_ve_statik_metotlar()
    test_fiziksel_limitler_ve_kapsulleme()
    test_mali_yasakli_ve_kimlik_belge_dogrulamalari()
    test_bes_alt_sinif_cok_bicimlilik()
    test_repository_sorgu_ve_filtreleme()
    test_servis_operasyonlari_ve_raporlama()
    print("=== TÜM TESTLER BAŞARIYLA GEÇTİ ===")
