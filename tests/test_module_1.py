from app.modules.module_1 import (
    ColdChainItem,
    FragileItem,
    HazardousItem,
    StandardItem,
    StockItemBase,
)
from app.modules.module_1.base import Depo
from app.modules.module_1.implementations import (
    StandartUrun,
    SogukZincirUrunu,
    HassasUrun,
    TehlikeliMaddeUrunu,
)
from app.modules.module_1.repository import DepoRepository, DepoServisi
from app.modules.module_1.exceptions import BolumUyumsuzluguHatasi, DepoHatasi, GecersizVeriHatasi, KapasiteAsimiHatasi, YetersizStokHatasi

# Alt sınıfların kritik eşik ve sevkiyat uygunluk polimorfizmini doğrular
def test_polimorfizm_ve_kritik_esik():
    standart = StandartUrun("Monitör", "U-1", "SKU-1", "R1", "GENEL-A", "Elektronik", 20, "in_stock", "karton_kutu", 12)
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
    urun = StandartUrun("Mouse", "U-10", "SKU-10", "R1", "GENEL-A", "Elektronik", 25, "in_stock", "karton_kutu", 10)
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


# Soyut Depo sınıfının doğrudan örneklenmesini ve yardımcı doğrulamaları test eder
def test_ek_depo_soyut_sinif_ve_yardimci_dogrulamalar():
    try:
        Depo()
        assert False
    except TypeError:
        pass
    assert Depo._metin_dogrula("  raf_a1  ", "Raf") == "raf_a1"
    assert Depo._sayi_dogrula(0, "Miktar") == 0
    try:
        Depo._metin_dogrula("", "Raf")
        assert False
    except ValueError:
        pass
    try:
        Depo._metin_dogrula("   ", "Raf")
        assert False
    except ValueError:
        pass
    try:
        Depo._metin_dogrula(True, "Raf")
        assert False
    except ValueError:
        pass
    try:
        Depo._sayi_dogrula(-5, "Miktar")
        assert False
    except ValueError:
        pass
    try:
        Depo._sayi_dogrula(True, "Miktar")
        assert False
    except ValueError:
        pass
    try:
        Depo._sayi_dogrula(2.5, "Miktar")
        assert False
    except ValueError:
        pass


# Negatif stok miktarının ürün oluşturma ve İngilizce setter arayüzlerinde reddedildiğini doğrular
def test_negatif_miktar_urun_olusturma_ve_setterda_reddedilir():
    try:
        StandardItem("Ürün", "U-NEG-1", "SKU-NEG-1", "R1", "GENEL-A", "Genel", -1, "in_stock", "karton_kutu", 5)
        assert False
    except GecersizVeriHatasi:
        pass

    urun = StandardItem("Ürün", "U-NEG-2", "SKU-NEG-2", "R1", "GENEL-A", "Genel", 5, "in_stock", "karton_kutu", 2)
    try:
        urun.quantity = -1
        assert False
    except GecersizVeriHatasi:
        pass


# Stok durumlarının sınıf metodu ile sunulduğunu ve doğrulamada kullanıldığını test eder
def test_gecerli_stok_durumlari_sinif_metodu():
    assert StandartUrun.gecerli_stok_durumlari() == (
        "in_stock",
        "low_stock",
        "out_of_stock",
    )
    try:
        StandartUrun("Ürün", "U-5", "SKU-5", "R1", "GENEL-A", "Genel", 1, "reserved", "karton_kutu")
        assert False
    except GecersizVeriHatasi:
        pass


# İngilizce sınıf ve alan arayüzlerinin Türkçe uygulamayla uyumunu doğrular
def test_ingilizce_sinif_ve_alan_arayuzleri():
    assert StockItemBase.__name__ == "StockItemBase"
    assert StandardItem.__name__ == "StandardItem"
    assert FragileItem.__name__ == "FragileItem"
    assert ColdChainItem.__name__ == "ColdChainItem"
    assert issubclass(StandardItem, StockItemBase)
    assert issubclass(FragileItem, StockItemBase)
    assert issubclass(ColdChainItem, StockItemBase)
    assert issubclass(HazardousItem, StockItemBase)
    assert StandartUrun is StandardItem

    urun = StandardItem(
        "Klavye",
        "U-EN-1",
        "SKU-EN-1",
        "R1",
        "GENEL-A",
        "Elektronik",
        20,
        "in_stock",
        package_type="karton_kutu",
        critical_threshold=10,
    )
    assert (urun.item_id, urun.name, urun.sku) == ("U-EN-1", "Klavye", "SKU-EN-1")
    assert urun.location == "GENEL-A/R1"
    assert urun.status == "in_stock"
    assert urun.package_type == "karton_kutu"

    urun.location = "GENEL-B/R2"
    urun.quantity = 5
    urun.package_type = "koruyucu_kutu"
    assert (urun.bolum, urun.raf, urun.miktar) == ("GENEL-B", "R2", 5)
    assert urun.status == "low_stock"
    assert urun.paketleme_turu == "koruyucu_kutu"

    hassas = FragileItem("Vazo", "U-EN-2", "SKU-EN-2", "R1", "HASSAS-A", "Dekor", 15, "in_stock", "yuksek")
    hassas.protection_level = "orta"
    assert hassas.kirilganlik_seviyesi == "orta"

    soguk = ColdChainItem("Aşı", "U-EN-3", "SKU-EN-3", "R1", "SOGUK-A", "Medikal", 30, "in_stock", 4.0, "2027-01-15")
    soguk.storage_temperature = 3.0
    assert soguk.hedef_sicaklik == 3.0

    sozluk_urunu = StandardItem.sozlukten_olustur({
        "item_id": "U-EN-4",
        "sku": "SKU-EN-4",
        "name": "Fare",
        "category": "Elektronik",
        "quantity": 12,
        "location": "GENEL-A/R3",
        "status": "in_stock",
        "package_type": "geri_donusturulebilir",
        "critical_threshold": 8,
    })
    assert sozluk_urunu.package_type == "geri_donusturulebilir"
    assert sozluk_urunu.critical_threshold == 8
    assert sozluk_urunu.location == "GENEL-A/R3"

    for urun_turu in (StandardItem, FragileItem, ColdChainItem, HazardousItem):
        try:
            urun_turu("Ürün", "U-EN-5", "SKU-EN-5", "R1", "GENEL-A", "Genel", 1, "in_stock")
            assert False
        except GecersizVeriHatasi:
            pass


# İngilizce alan adlarıyla girilen ürünün repository tarafından yüklendiğini doğrular
def test_repository_ingilizce_urun_verisi_yukler():
    repo = DepoRepository()
    servis = DepoServisi(repo)
    eklenen = servis.sozluklerden_toplu_yukle([
        {
            "type": "standard",
            "item_id": "U-EN-6",
            "sku": "SKU-EN-6",
            "name": "Kulaklık",
            "category": "Elektronik",
            "quantity": 20,
            "location": "GENEL-A/R1",
            "status": "in_stock",
            "package_type": "koruyucu_kutu",
            "critical_threshold": 8,
        }
    ])

    urun = repo.id_ile_bul("U-EN-6")
    assert eklenen == 1
    assert isinstance(urun, StandardItem)
    assert urun.location == "GENEL-A/R1"
    assert urun.package_type == "koruyucu_kutu"


# Depo servisinin kritik stok listeleme ve SKU arama işlevlerini doğrular
def test_servis_kritik_stok_listeleme_ve_sku_arama():
    repo = DepoRepository()
    servis = DepoServisi(repo)
    urun = StandardItem("Ürün", "U-SRV-1", "SKU-SRV-1", "R1", "GENEL-A", "Genel", 4, "in_stock", "karton_kutu", 5)
    servis.urunu_depoya_yerlestir(urun)

    assert servis.sku_ile_ara("SKU-SRV-1") is urun
    assert servis.sku_ile_ara("SKU-YOK") is None
    assert servis.kritik_stoklari_listele() == [urun]

    try:
        servis.sku_ile_ara("")
        assert False
    except GecersizVeriHatasi:
        pass


# Boş DepoRepository üzerinde geçerli filtre çağrılarının boş liste döndürmesini doğrular
def test_ek_repo_bos_liste_ve_gecerli_durum_filtreleri():
    repo = DepoRepository()
    assert repo.tumunu_listele() == []
    assert repo.kategoriye_gore_filtrele("Elektronik") == []
    assert repo.rafa_gore_filtrele("GENEL", "R1") == []
    assert repo.bolume_gore_filtrele("GENEL") == []
    assert repo.stok_durumuna_gore_filtrele("in_stock") == []
    assert repo.stok_durumuna_gore_filtrele("low_stock") == []
    assert repo.stok_durumuna_gore_filtrele("out_of_stock") == []


# DepoRepository stok_var_mi metodunun negatif, ondalıklı ve boolean adetleri reddetmesini doğrular
def test_ek_repo_stok_var_mi_negatif_ve_ondalik_reddi():
    repo = DepoRepository()
    try:
        repo.stok_var_mi("SKU-1", -4)
        assert False
    except ValueError:
        pass
    try:
        repo.stok_var_mi("SKU-1", 2.5)
        assert False
    except ValueError:
        pass
    try:
        repo.stok_var_mi("SKU-1", False)
        assert False
    except ValueError:
        pass


# DepoServisi raf kapasitesi, boşluk hesabı ve hatalı parametre sınırlarını doğrular
def test_ek_servis_kapasite_ve_raf_bosluk_sinirlari():
    repo = DepoRepository()
    try:
        DepoServisi(repo, -15)
        assert False
    except ValueError:
        pass
    try:
        DepoServisi(repo, 12.5)
        assert False
    except ValueError:
        pass
    servis = DepoServisi(repo, 80)
    assert servis.raf_kapasitesi_getir("  genel  ") == 80
    assert servis.raftaki_toplam_miktar("GENEL", "R1") == 0
    assert servis.rafta_kalan_bosluk("GENEL", "R1") == 80
    try:
        servis.bolum_kapasitesi_tanimla("", 50)
        assert False
    except ValueError:
        pass
    try:
        servis.bolum_kapasitesi_tanimla(True, 50)
        assert False
    except ValueError:
        pass
    try:
        servis.bolum_kapasitesi_tanimla("GENEL", -20)
        assert False
    except ValueError:
        pass
    try:
        servis.raf_kapasitesi_getir("   ")
        assert False
    except ValueError:
        pass


# DepoServisi toplu sevkiyat kontrolünün çoklu sorunlu ürünleri raporlamasını doğrular
def test_ek_servis_toplu_sevkiyat_coklu_sorunlu_urun():
    repo = DepoRepository()
    servis = DepoServisi(repo)
    try:
        servis.toplu_sevkiyat_kontrolu("SKU-1")
        assert False
    except ValueError:
        pass
    try:
        servis.toplu_sevkiyat_kontrolu([("SKU-1", -3)])
        assert False
    except ValueError:
        pass
    rapor = servis.toplu_sevkiyat_kontrolu([("YOK-1", 2), ("YOK-2", 5)])
    assert rapor["hazir_mi"] is False
    assert rapor["uygun_sayisi"] == 0
    assert len(rapor["sorunlu_urunler"]) == 2
    assert rapor["sorunlu_urunler"][0]["sku"] == "YOK-1"
    assert rapor["sorunlu_urunler"][1]["sku"] == "YOK-2"


# DepoServisi işlem geçmişi limit ve tüm geçerli işlem tipi filtrelerini doğrular
def test_ek_servis_islem_gecmisi_ve_tum_gecerli_tipler():
    repo = DepoRepository()
    servis = DepoServisi(repo)
    try:
        servis.islem_gecmisini_getir(-2)
        assert False
    except ValueError:
        pass
    try:
        servis.islem_gecmisini_getir(1.5)
        assert False
    except ValueError:
        pass
    try:
        servis.islem_tipine_gore_gecmis("")
        assert False
    except ValueError:
        pass
    try:
        servis.islem_tipine_gore_gecmis(True)
        assert False
    except ValueError:
        pass
    for islem_tipi in ("yerlestirme", "stok_ekle", "stok_cikar", "transfer", "sayim_duzeltme"):
        assert servis.islem_tipine_gore_gecmis(islem_tipi) == []


# DepoServisi sözlükten toplu yükleme metodunun hatalı kayıt yapılarını reddetmesini doğrular
def test_ek_servis_sozluk_yukleme_hatali_kayit_turleri():
    repo = DepoRepository()
    servis = DepoServisi(repo)
    try:
        servis.sozluklerden_toplu_yukle("gecersiz_liste")
        assert False
    except ValueError:
        pass
    try:
        servis.sozluklerden_toplu_yukle(["sozluk_degil"])
        assert False
    except ValueError:
        pass
    try:
        servis.sozluklerden_toplu_yukle([{"tip": ""}])
        assert False
    except ValueError:
        pass
    try:
        servis.sozluklerden_toplu_yukle([{"tip": True}])
        assert False
    except ValueError:
        pass


# DepoServisi fiziksel sayım metodunun geçersiz SKU ve adet girdilerini reddetmesini doğrular
def test_ek_servis_fiziksel_sayim_hatali_girdiler():
    repo = DepoRepository()
    servis = DepoServisi(repo)
    try:
        servis.fiziksel_sayim_yap("gecersiz_liste")
        assert False
    except ValueError:
        pass
    try:
        servis.fiziksel_sayim_yap([("", 3)])
        assert False
    except ValueError:
        pass
    try:
        servis.fiziksel_sayim_yap([(True, 3)])
        assert False
    except ValueError:
        pass
    try:
        servis.fiziksel_sayim_yap([("SKU-1", 4.5)])
        assert False
    except ValueError:
        pass
    sonuc = servis.fiziksel_sayim_yap([("KAYIP-A", 0), ("KAYIP-B", 7)])
    assert sonuc["tam_uyumlu_mu"] is False
    assert sonuc["uyumlu_sayisi"] == 0
    assert len(sonuc["fark_listesi"]) == 2


# DepoServisi sayım düzeltme doğrulamalarını ve bölüm doluluk raporu anahtarlarını test eder
def test_ek_servis_sayim_duzeltme_ve_doluluk_raporu_alanlari():
    repo = DepoRepository()
    servis = DepoServisi(repo)
    try:
        servis.sayim_farki_duzelt("YOK-ID", -1)
        assert False
    except ValueError:
        pass
    try:
        servis.sayim_farki_duzelt("YOK-ID", True)
        assert False
    except ValueError:
        pass
    try:
        servis.sayim_farki_duzelt("YOK-ID", 2.5)
        assert False
    except ValueError:
        pass
    rapor = servis.bolum_doluluk_raporu("  soguk_1  ")
    assert rapor["bolum"] == "SOGUK_1"
    assert rapor["cesit_sayisi"] == 0
    assert rapor["toplam_miktar"] == 0
    assert rapor["aktif_raf_sayisi"] == 0
    assert rapor["doluluk_orani"] == 0.0


# Özel depo istisna hiyerarşisinin doğru türleri fırlattığını doğrular
def test_ek_ozel_istisna_hiyerarsisi():
    repo = DepoRepository()
    servis = DepoServisi(repo, varsayilan_raf_kapasitesi=10)
    soguk = SogukZincirUrunu("Süt", "U-90", "SKU-90", "R1", "GENEL-A", "Gıda", 5, "in_stock", 4.0, "2027-01-15")
    try:
        servis.urunu_depoya_yerlestir(soguk)
        assert False
    except BolumUyumsuzluguHatasi as hata:
        assert isinstance(hata, DepoHatasi)
        assert isinstance(hata, ValueError)

    standart = StandartUrun("Kalem", "U-91", "SKU-91", "R1", "GENEL-A", "Kırtasiye", 15, "in_stock", "karton_kutu", 10)
    try:
        servis.urunu_depoya_yerlestir(standart)
        assert False
    except KapasiteAsimiHatasi as hata:
        assert isinstance(hata, DepoHatasi)

    try:
        repo.stok_azalt("YOK-SKU", 1)
        assert False
    except YetersizStokHatasi as hata:
        assert isinstance(hata, DepoHatasi)

    try:
        Depo._metin_dogrula("", "Ad")
        assert False
    except GecersizVeriHatasi as hata:
        assert isinstance(hata, DepoHatasi)


def test_sifir_ve_negatif_bolum_kapasitesi_reddedilir():
    repo = DepoRepository()
    servis = DepoServisi(repo, varsayilan_raf_kapasitesi=20)

    try:
        servis.bolum_kapasitesi_tanimla("GENEL-A", 0)
        assert False
    except GecersizVeriHatasi:
        pass


def test_ayni_rafa_transfer_kapasiteyi_yeniden_asmaz():
    repo = DepoRepository()
    servis = DepoServisi(repo, varsayilan_raf_kapasitesi=30)
    urun = StandartUrun("Kalem", "U-92", "SKU-92", "R1", "GENEL-A", "Kırtasiye", 30, "in_stock", "karton_kutu", 10)
    servis.urunu_depoya_yerlestir(urun)

    servis.raf_transferi_yap("U-92", "  genel-a  ", "  r1  ")
    assert urun.bolum == "GENEL-A"
    assert urun.raf == "R1"


def test_soguk_urun_sozluk_yuklemede_skt_korunur():
    repo = DepoRepository()
    servis = DepoServisi(repo, varsayilan_raf_kapasitesi=50)
    eklenen = servis.sozluklerden_toplu_yukle([
        {
            "tip": "soguk",
            "ad": "Yoğurt",
            "urun_id": "U-93",
            "sku": "SKU-93",
            "raf": "R1",
            "bolum": "SOGUK-A",
            "kategori": "Gıda",
            "miktar": 10,
            "stok_durumu": "in_stock",
            "hedef_sicaklik": 5,
            "son_kullanma_tarihi": "2027-01-15",
        }
    ])

    urun = repo.id_ile_bul("U-93")
    assert eklenen == 1
    assert urun.hedef_sicaklik == 5
    assert urun.son_kullanma_tarihi == "2027-01-15"