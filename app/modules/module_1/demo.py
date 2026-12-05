try:
    from .implementations import StandartUrun, SogukZincirUrunu, HassasUrun, TehlikeliMaddeUrunu
    from .repository import DepoRepository, DepoServisi
except ImportError:
    from implementations import StandartUrun, SogukZincirUrunu, HassasUrun, TehlikeliMaddeUrunu
    from repository import DepoRepository, DepoServisi


# Örnek depo havuzu, bölüm kapasiteleri ve 4 farklı tipte 6 ürün oluşturur
def ornek_depo_olustur():
    repo = DepoRepository()
    servis = DepoServisi(repo, varsayilan_raf_kapasitesi=120)

    servis.bolum_kapasitesi_tanimla("SOGUK-A", 80)
    servis.bolum_kapasitesi_tanimla("TEHLIKE-B", 60)
    servis.bolum_kapasitesi_tanimla("HASSAS-C", 50)

    urunler = [
        StandartUrun("URN-101", "Kablosuz Klavye", "SKU-KLV-01", "Elektronik", 45, "GENEL-A", "R1", 730),
        StandartUrun("URN-102", "Ofis Sandalyesi", "SKU-SND-02", "Mobilya", 8, "GENEL-A", "R2", 1825),
        SogukZincirUrunu("URN-201", "Organik Süt 1L", "SKU-SUT-01", "Gıda", 35, "SOGUK-A", "R1", 2.0, 6.0, 4.2),
        SogukZincirUrunu("URN-202", "Dondurulmuş Somon", "SKU-SMN-02", "Gıda", 20, "SOGUK-A", "R2", -20.0, -15.0, -9.5),
        HassasUrun("URN-301", "Kristal Avize", "SKU-AVZ-01", "Aydınlatma", 12, "HASSAS-C", "R1", "yuksek", 2),
        TehlikeliMaddeUrunu("URN-401", "Endüstriyel Çözücü", "SKU-COZ-01", "Kimyasal", 18, "TEHLIKE-B", "R1", "Yanıcı Sıvı", True),
    ]

    servis.toplu_urun_yerlestir(urunler)
    return repo, servis


# Tüm ürün tipleri üzerinde çok biçimli metotların ortak çalışmasını gösterir
def polimorfizm_ozetlerini_goster(repo):
    print("\n--- 1. POLİMORFİK ÜRÜN ÖZETLERİ VE SEVKİYAT DURUMU ---")
    for urun in repo.tumunu_listele():
        uygunluk = "Uygun" if urun.sevkiyat_uygun_mu() else "Uygun Değil"
        print(
            f"[{urun.sku}] {urun.depolama_ozeti()} | "
            f"Kritik Eşik: {urun.kritik_esik_hesapla()} | "
            f"Durum: {urun.stok_durumu} | Sevkiyat: {uygunluk}"
        )


# Bölüm kısıtlarını, raf kapasitesi aşımını ve raf transferini test eder
def kural_ve_transfer_senaryosu(servis):
    print("\n--- 2. BÖLÜM KURALLARI, KAPASİTE VE RAF TRANSFERİ ---")
    hatali_soguk = SogukZincirUrunu("URN-999", "Taze Peynir", "SKU-PEY-99", "Gıda", 10, "GENEL-A", "R1", 2.0, 6.0, 4.0)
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
        ("SKU-SMN-02", 5),
        ("SKU-AVZ-01", 50),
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
            f"{rapor['toplam_miktar']}/{rapor['kapasite']} adet (%{rapor['doluluk_orani']})"
        )


# Temel iş kurallarını ve stok tutarlılığını assert kontrolleriyle doğrular
def temel_dogrulama_kontrolleri(repo, servis):
    print("\n--- 6. TEMEL DOĞRULAMA KONTROLLERİ ---")
    assert len(repo) == 6
    assert repo.toplam_stok_adedi() == 142

    klavye = repo.id_ile_getir("URN-101")
    assert klavye.miktar == 49
    assert klavye.bolum == "GENEL-B"
    assert klavye.raf == "R3"

    assert len(servis.sevkiyat_engelli_urunler()) == 1
    assert len(servis.sevkiyata_hazir_urunler()) == 5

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
    temel_dogrulama_kontrolleri(repo, servis)


if __name__ == "__main__":
    demo_calistir()