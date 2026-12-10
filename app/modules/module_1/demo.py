from pathlib import Path
import sys


try:
    from .implementations import StandardItem, ColdChainItem, FragileItem, HazardousItem
    from .repository import DepoRepository, DepoServisi
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from app.modules.module_1.implementations import StandardItem, ColdChainItem, FragileItem, HazardousItem
    from app.modules.module_1.repository import DepoRepository, DepoServisi


# Örnek depo havuzu, bölüm kapasiteleri ve 4 farklı tipte 6 ürün oluşturur
def ornek_depo_olustur():
    repo = DepoRepository()
    servis = DepoServisi(repo, varsayilan_raf_kapasitesi=120)

    servis.bolum_kapasitesi_tanimla("SOGUK-A", 80)
    servis.bolum_kapasitesi_tanimla("TEHLIKE-B", 60)
    servis.bolum_kapasitesi_tanimla("HASSAS-C", 50)

    urunler = [
        StandardItem("Kablosuz Klavye", "URN-101", "SKU-KLV-01", "R1", "GENEL-A", "Elektronik", 45, "in_stock", "karton_kutu", 15),
        StandardItem("Ofis Sandalyesi", "URN-102", "SKU-SND-02", "R2", "GENEL-A", "Mobilya", 8, "in_stock", "ahsap_kasa", 10),
        ColdChainItem("Organik Süt 1L", "URN-201", "SKU-SUT-01", "R1", "SOGUK-A", "Gıda", 35, "in_stock", 4.0, "2026-12-20"),
        ColdChainItem("Dondurulmuş Somon", "URN-202", "SKU-SMN-02", "R2", "SOGUK-A", "Gıda", 20, "in_stock", -18.0, "2027-03-15"),
        FragileItem("Kristal Avize", "URN-301", "SKU-AVZ-01", "R1", "HASSAS-C", "Aydınlatma", 12, "in_stock", "yuksek"),
        HazardousItem("Zehirli Kimyasal", "URN-401", "SKU-COZ-01", "R1", "TEHLIKE-B", "Kimyasal", 18, "in_stock", "zehirli", False),
    ]

    servis.toplu_urun_yerlestir(urunler)
    return repo, servis


# Tüm ürün tipleri üzerinde çok biçimli metotların ortak çalışmasını gösterir
def polimorfizm_ozetlerini_goster(repo):
    print("\n--- 1. POLİMORFİK ÜRÜN ÖZETLERİ VE SEVKİYAT DURUMU ---")
    for urun in repo.tumunu_listele():
        uygunluk = "Uygun" if urun.sevkiyat_uygun_mu(1) else "Uygun Değil"
        print(
            f"[{urun.sku}] {urun.depolama_ozeti()} | "
            f"Kritik Eşik: {urun.kritik_esik_hesapla()} | "
            f"Durum: {urun.stok_durumu} | Sevkiyat: {uygunluk}"
        )


# Bölüm kısıtlarını, raf kapasitesi aşımını ve raf transferini test eder
def kural_ve_transfer_senaryosu(servis):
    print("\n--- 2. BÖLÜM KURALLARI, KAPASİTE VE RAF TRANSFERİ ---")
    hatali_soguk = ColdChainItem("Taze Peynir", "URN-999", "SKU-PEY-99", "R1", "GENEL-A", "Gıda", 10, "in_stock", 4.0, "2026-12-25")
    try:
        servis.urunu_depoya_yerlestir(hatali_soguk)
    except ValueError as hata:
        print(f"Beklenen Bölüm Hatası Yakalandı: {hata}")

    try:
        servis.stoga_ekle("URN-101", 200)
    except ValueError as hata:
        print(f"Beklenen Kapasite Hatası Yakalandı: {hata}")

    servis.raf_transferi_yap("URN-101", "GENEL-B", "R3")
    yeni_stok = servis.stoga_ekle("URN-101", 15)
    kalan_stok = servis.stoktan_cikar("URN-101", 5)
    print(f"URN-101 GENEL-B/R3 rafına taşındı. Güncel stok: {yeni_stok} -> {kalan_stok}")


# Sipariş modülü SKU köprüsünü ve toplu sevkiyat kontrolünü çalıştırır
def siparis_koprusu_ve_sevkiyat_testi(repo, servis):
    print("\n--- 3. SİPARİŞ SKU KÖPRÜSÜ VE TOPLU SEVKİYAT KONTROLÜ ---")
    if repo.stok_var_mi("SKU-KLV-01", 10):
        kalan = repo.stok_azalt("SKU-KLV-01", 10)
        print(f"Sipariş onayı sonrası SKU-KLV-01 kalan stok: {kalan}")
        iade_sonrasi = repo.stok_artir("SKU-KLV-01", 4)
        print(f"Kısmi sipariş iptali sonrası SKU-KLV-01 stok: {iade_sonrasi}")

    sevkiyat_talebi = [
        ("SKU-KLV-01", 10),
        ("SKU-AVZ-01", 12),
        ("SKU-SMN-02", 50),
        ("SKU-YOK-00", 1),
    ]
    sevkiyat_sonucu = servis.toplu_sevkiyat_kontrolu(sevkiyat_talebi)
    print(f"Toplu Sevkiyat Hazır mı?: {sevkiyat_sonucu['hazir_mi']} (Uygun: {sevkiyat_sonucu['uygun_sayisi']})")
    for sorun in sevkiyat_sonucu["sorunlu_urunler"]:
        print(f"  - Sorunlu Kalem [{sorun['sku']}]: {sorun['sebep']}")


# Kategori dağılımını, bölüm filtrelemesini ve tedarik önerilerini yazdırır
def kategori_ve_tedarik_analizi(repo, servis):
    print("\n--- 4. KATEGORİ DAĞILIMI VE TEDARİK ÖNERİLERİ ---")
    print(servis.depo_genel_durum_metni())

    kategori_dagilimi = repo.kategori_stok_ozeti()
    for kategori, toplam in kategori_dagilimi.items():
        print(f"  - Kategori [{kategori}]: {toplam} adet")

    soguk_urunler = repo.bolume_gore_filtrele("SOGUK-A")
    print(f"SOGUK-A Bölümündeki Ürün Çeşidi: {len(soguk_urunler)}")

    oneriler = repo.tedarik_onerisi_listele()
    for oneri in oneriler:
        print(
            f"  - Tedarik Önerisi [{oneri['sku']}]: {oneri['ad']} "
            f"(Mevcut: {oneri['mevcut']}, Önerilen Sipariş: +{oneri['onerilen_siparis']})"
        )


# Sevkiyata hazır ve sevkiyat engelli ürün listelerini raporlar
def sevkiyat_uygunluk_listesi_yazdir(servis):
    print("\n--- 5. SEVKİYAT UYGUNLUK VE TÜM BÖLÜMLER RAPORU ---")
    hazirlar = servis.sevkiyata_hazir_urunler()
    engelliler = servis.sevkiyat_engelli_urunler()
    print(f"Sevkiyata Hazır Ürün Sayısı: {len(hazirlar)} | Sevkiyat Engelli: {len(engelliler)}")

    for urun in engelliler:
        print(f"  - Sevkiyata Uygun Değil: [{urun.sku}] {urun.ad}")

    for rapor in servis.tum_bolumlerin_ozeti():
        print(
            f"  - Bölüm {rapor['bolum']}: {rapor['cesit_sayisi']} çeşit, "
            f"{rapor['toplam_miktar']} adet, Aktif Raf: {rapor['aktif_raf_sayisi']} (%{rapor['doluluk_orani']})"
        )


# Sözlükten toplu yükleme, fiziksel sayım düzeltmesi ve alt sınıf kurallarını gösterir
def fiziksel_sayim_ve_ozel_kurallar_senaryosu(repo, servis):
    print("\n--- 6. SÖZLÜK YÜKLEME, FİZİKSEL SAYIM VE ÖZEL KURALLAR ---")
    eklenen = servis.sozluklerden_toplu_yukle([
        {
            "tip": "standart",
            "ad": "USB-C Kablo",
            "urun_id": "URN-103",
            "sku": "SKU-KBL-03",
            "raf": "R1",
            "bolum": "GENEL-A",
            "kategori": "Elektronik",
            "miktar": 30,
            "stok_durumu": "in_stock",
            "paketleme_turu": "koruyucu_kutu",
            "kritik_esik": 10,
        }
    ])
    print(f"Sözlükten Toplu Yüklenen Ürün Sayısı: {eklenen}")

    sut = repo.id_ile_bul("URN-201")
    avize = repo.id_ile_bul("URN-301")
    kimyasal = repo.id_ile_bul("URN-401")
    print(f"Süt 3.5°C Sıcaklık Uygunluğu: {sut.sicaklik_uygun_mu(3.5)}")
    print(f"Kristal Avize Maksimum İstif: {avize.maksimum_istif_sayisi()} koli")
    print(f"Kimyasal Güvenlik Talimatı: {kimyasal.guvenlik_talimati()}")

    sayim = servis.fiziksel_sayim_yap([("SKU-KBL-03", 28), ("SKU-AVZ-01", 12)])
    print(f"Fiziksel Sayım Tam Uyumlu mu?: {sayim['tam_uyumlu_mu']} (Fark Sayısı: {len(sayim['fark_listesi'])})")
    fark = servis.sayim_farki_duzelt("URN-103", 28)
    print(f"URN-103 Sayım Farkı Düzeltildi (Fark: {fark}) | Toplam Düzeltme Kaydı: {len(servis.islem_tipine_gore_gecmis('sayim_duzeltme'))}")


# Temel iş kurallarını ve stok tutarlılığını assert kontrolleriyle doğrular
def temel_dogrulama_kontrolleri(repo, servis):
    print("\n--- 7. TEMEL DOĞRULAMA KONTROLLERİ ---")
    assert len(repo) == 7
    assert repo.toplam_stok_adedi() == 170

    klavye = repo.id_ile_bul("URN-101")
    assert klavye.miktar == 49
    assert klavye.bolum == "GENEL-B"
    assert klavye.raf == "R3"

    assert len(servis.sevkiyat_engelli_urunler()) == 1
    assert len(servis.sevkiyata_hazir_urunler()) == 6
    assert len(servis.islem_tipine_gore_gecmis("sayim_duzeltme")) == 1

    yetersiz_stok_hatasi = False
    try:
        servis.stoktan_cikar("URN-101", 999)
    except ValueError:
        yetersiz_stok_hatasi = True
    assert yetersiz_stok_hatasi
    print("Tüm doğrulama kontrolleri hatasız tamamlandı.")


# Tüm depo modülü demo adımlarını sırasıyla başlatır
def demo_calistir():
    repo, servis = ornek_depo_olustur()
    polimorfizm_ozetlerini_goster(repo)
    kural_ve_transfer_senaryosu(servis)
    siparis_koprusu_ve_sevkiyat_testi(repo, servis)
    kategori_ve_tedarik_analizi(repo, servis)
    sevkiyat_uygunluk_listesi_yazdir(servis)
    fiziksel_sayim_ve_ozel_kurallar_senaryosu(repo, servis)
    temel_dogrulama_kontrolleri(repo, servis)


if __name__ == "__main__":
    demo_calistir()