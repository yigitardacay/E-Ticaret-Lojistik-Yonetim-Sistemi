from app.modules.module_1.implementations import (
    StandartUrun,
    SogukZincirUrunu,
    HassasUrun,
    TehlikeliMaddeUrunu,
)
from app.modules.module_1.repository import DepoRepository, DepoServisi


# Alt sınıfların kritik eşik ve sevkiyat uygunluk polimorfizmini doğrular
def test_polimorfizm_ve_kritik_esik():
    standart = StandartUrun("Monitör", "U-1", "SKU-1", "R1", "GENEL-A", "Elektronik", 20, "in_stock", 12)
    soguk = SogukZincirUrunu("Aşı", "U-2", "SKU-2", "R1", "SOGUK-A", "Medikal", 30, "in_stock", -10.0, "2026-12-30")
    hassas = HassasUrun("Vazo", "U-3", "SKU-3", "R1", "HASSAS-A", "Dekor", 15, "in_stock", "yuksek")
    tehlikeli = TehlikeliMaddeUrunu("Asit", "U-4", "SKU-4", "R1", "TEHLIKE-A", "Kimya", 10, "in_stock", "zehirli", False)

    assert standart.kritik_esik_hesapla() == 12
    assert soguk.kritik_esik_hesapla() == 25
    assert hassas.kritik_esik_hesapla() == 20
    assert hassas.stok_durumu == "low_stock"
    assert hassas.sevkiyat_uygun_mu(10) is True
    assert hassas.sevkiyat_uygun_mu(11) is False
    assert tehlikeli.sevkiyat_uygun_mu(1) is False


# Depo havuzu CRUD, filtreleme ve sipariş stok köprüsü metotlarını test eder
def test_repository_crud_ve_stok_islemleri():
    repo = DepoRepository()
    urun = StandartUrun("Mouse", "U-10", "SKU-10", "R1", "GENEL-A", "Elektronik", 25, "in_stock", 10)
    repo.urun_ekle(urun)

    assert len(repo) == 1
    assert repo.urun_var_mi("U-10") is True
    assert repo.sku_ile_bul("SKU-10").ad == "Mouse"
    assert repo.stok_var_mi("SKU-10", 20) is True
    assert repo.stok_azalt("SKU-10", 10) == 15
    assert repo.stok_artir("SKU-10", 5) == 20
    assert len(repo.kategoriye_gore_filtrele("elektronik")) == 1
    assert len(repo.bolume_gore_filtrele("genel-a")) == 1

    silinen = repo.urun_sil("U-10")
    assert silinen.urun_id == "U-10"
    assert len(repo) == 0


# Bölüm kısıtları, raf kapasitesi, raf transferi ve raporlama servislerini doğrular
def test_depo_servisi_kurallar_ve_raporlar():
    repo = DepoRepository()
    servis = DepoServisi(repo, varsayilan_raf_kapasitesi=50)
    servis.bolum_kapasitesi_tanimla("SOGUK-A", 40)

    hatali = SogukZincirUrunu("Süt", "U-20", "SKU-20", "R1", "GENEL-A", "Gıda", 10, "in_stock", 4.0, "2026-12-31")
    bolum_hatasi = False
    try:
        servis.urunu_depoya_yerlestir(hatali)
    except ValueError:
        bolum_hatasi = True
    assert bolum_hatasi is True

    dogru = SogukZincirUrunu("Süt", "U-21", "SKU-21", "R1", "SOGUK-A", "Gıda", 30, "in_stock", 4.0, "2026-12-31")
    servis.urunu_depoya_yerlestir(dogru)
    assert servis.rafta_kalan_bosluk("SOGUK-A", "R1") == 10

    servis.raf_transferi_yap("U-21", "SOGUK-B", "R2")
    assert dogru.bolum == "SOGUK-B"
    assert dogru.raf == "R2"
    assert len(servis.sevkiyata_hazir_urunler()) == 1
    assert len(servis.tum_bolumlerin_ozeti()) == 1