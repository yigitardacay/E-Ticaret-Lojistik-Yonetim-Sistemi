from .base import Depo
from .exceptions import (
    BolumUyumsuzluguHatasi,
    DepoHatasi,
    GecersizVeriHatasi,
    KapasiteAsimiHatasi,
    YetersizStokHatasi,
)
from .implementations import StandartUrun, SogukZincirUrunu, HassasUrun, TehlikeliMaddeUrunu


# Depodaki ürün nesnelerini bellekte saklayan ve temel CRUD işlemlerini yöneten sınıf
class DepoRepository:
    # Ürünlerin ID anahtarıyla tutulacağı boş depo sözlüğünü başlatır
    def __init__(self):
        self._urunler = {}

    # Geçerli bir depo ürününü ID ve SKU benzersizliğini kontrol ederek ekler
    def urun_ekle(self, urun):
        if not isinstance(urun, Depo):
            raise GecersizVeriHatasi("Sadece Depo sınıfından türeyen ürünler eklenebilir.")
        if urun.urun_id in self._urunler:
            raise DepoHatasi(f"'{urun.urun_id}' ID'li ürün zaten kayıtlı.")
        if self.sku_ile_bul(urun.sku) is not None:
            raise DepoHatasi(f"'{urun.sku}' SKU kodlu ürün zaten kayıtlı.")
        self._urunler[urun.urun_id] = urun

    # Ürün kimliğine göre depodaki ürünü arar ve bulursa döndürür
    def id_ile_bul(self, urun_id):
        if urun_id in self._urunler:
            return self._urunler[urun_id]
        return None

    # SKU koduna göre depodaki ürünü arar ve bulursa döndürür
    def sku_ile_bul(self, sku):
        for urun_id in self._urunler:
            urun = self._urunler[urun_id]
            if urun.sku == sku:
                return urun
        return None

    # Belirtilen ID'ye sahip ürünü depodan siler ve silinen nesneyi döndürür
    def urun_sil(self, urun_id):
        if urun_id not in self._urunler:
            raise YetersizStokHatasi(f"'{urun_id}' ID'li ürün bulunamadı.")
        silinen = self._urunler[urun_id]
        del self._urunler[urun_id]
        return silinen

    # Verilen ID'ye sahip ürünün depoda kayıtlı olup olmadığını kontrol eder
    def urun_var_mi(self, urun_id):
        return urun_id in self._urunler

    # Depodaki tüm ürün nesnelerini liste halinde döndürür
    def tumunu_listele(self):
        urun_listesi = []
        for urun_id in self._urunler:
            urun_listesi.append(self._urunler[urun_id])
        return urun_listesi

    # Depoda kayıtlı toplam ürün çeşidi sayısını döndürür
    def __len__(self):
        return len(self._urunler)

    # Depo havuzunun özet bilgisini metin formatında döndürür
    def __str__(self):
        return f"DepoRepository (Kayıtlı Ürün Çeşidi: {len(self._urunler)})"

    # Verilen kategori adına uyan depo ürünlerini liste halinde döndürür
    def kategoriye_gore_filtrele(self, kategori):
        if isinstance(kategori, bool) or not isinstance(kategori, str) or not kategori.strip():
            raise GecersizVeriHatasi("Kategori değeri boş olmayan metin olmalı")
        sonuc = []
        for urun_id in self._urunler:
            urun = self._urunler[urun_id]
            if urun.kategori.lower() == kategori.strip().lower():
                sonuc.append(urun)
        return sonuc

    # Belirtilen bölüm ve raftaki ürünleri filtreleyerek döndürür
    def rafa_gore_filtrele(self, bolum, raf):
        if (not isinstance(bolum, str) or not isinstance(raf, str)
                or not bolum.strip() or not raf.strip()):
            raise GecersizVeriHatasi("Bölüm ve raf boş olmayan metin olmalı")
        temiz_bolum = bolum.strip().upper()
        temiz_raf = raf.strip().upper()
        sonuc = []
        for urun_id in self._urunler:
            urun = self._urunler[urun_id]
            if urun.bolum.upper() == temiz_bolum and urun.raf.upper() == temiz_raf:
                sonuc.append(urun)
        return sonuc

    # Stok durumuna göre ürünleri listeler
    def stok_durumuna_gore_filtrele(self, durum):
        if durum not in ("in_stock", "low_stock", "out_of_stock"):
            raise GecersizVeriHatasi("Geçersiz stok durumu")
        sonuc = []
        for urun_id in self._urunler:
            urun = self._urunler[urun_id]
            if urun.stok_durumu == durum:
                sonuc.append(urun)
        return sonuc

    # Kritik eşik altında kalan veya stoğu tükenen ürünleri listeler
    def kritik_stoklari_listele(self):
        sonuc = []
        for urun_id in self._urunler:
            urun = self._urunler[urun_id]
            if urun.stok_durumu in ("low_stock", "out_of_stock"):
                sonuc.append(urun)
        return sonuc

    # Depodaki tüm ürünlerin toplam stok adedini hesaplayıp döndürür
    def toplam_stok_adedi(self):
        toplam = 0
        for urun_id in self._urunler:
            toplam += self._urunler[urun_id].miktar
        return toplam

    # Verilen SKU kodlu üründen talep edilen adet kadar stok olup olmadığını kontrol eder
    def stok_var_mi(self, stok_kodu, adet):
        if isinstance(adet, bool) or not isinstance(adet, int) or adet <= 0:
            raise GecersizVeriHatasi("Adet pozitif tam sayı olmalıdır.")
        urun = self.sku_ile_bul(stok_kodu)
        if urun is None:
            return False
        return urun.miktar >= adet

    # Sipariş onaylandığında ilgili SKU kodlu ürünün stoğundan belirtilen adedi düşer
    def stok_azalt(self, stok_kodu, adet):
        urun = self.sku_ile_bul(stok_kodu)
        if urun is None:
            raise YetersizStokHatasi(f"'{stok_kodu}' SKU kodlu ürün bulunamadı")
        urun.stok_cikar(adet)
        return urun.miktar

    # Sipariş iptal edildiğinde ilgili SKU kodlu ürünün stoğuna belirtilen adedi geri ekler
    def stok_artir(self, stok_kodu, adet):
        urun = self.sku_ile_bul(stok_kodu)
        if urun is None:
            raise YetersizStokHatasi(f"'{stok_kodu}' SKU kodlu ürün bulunamadı.")
        urun.stok_ekle(adet)
        return urun.miktar

    # Belirtilen depo bölümündeki tüm ürünleri filtreleyerek listeler
    def bolume_gore_filtrele(self, bolum):
        if isinstance(bolum, bool) or not isinstance(bolum, str) or not bolum.strip():
            raise GecersizVeriHatasi("bolum boş olmayan metin olmalı")
        temiz_bolum = bolum.strip().upper()
        sonuc = []
        for urun_id in self._urunler:
            urun = self._urunler[urun_id]
            if urun.bolum.upper() == temiz_bolum:
                sonuc.append(urun)
        return sonuc

    # Kritik stok seviyesindeki ürünler için önerilen sipariş miktarlarını hesaplar
    def tedarik_onerisi_listele(self):
        oneriler = []
        for urun in self.kritik_stoklari_listele():
            hedef_stok = urun.kritik_esik_hesapla() * 2
            eksik_adet = hedef_stok - urun.miktar
            if eksik_adet > 0:
                oneriler.append({
                    "urun_id": urun.urun_id,
                    "sku": urun.sku,
                    "ad": urun.ad,
                    "mevcut": urun.miktar,
                    "onerilen_siparis": eksik_adet,
                })
        return oneriler

    # Kategori bazında toplam stok miktarlarını sözlük olarak döndürür
    def kategori_stok_ozeti(self):
        ozet = {}
        for urun_id in self._urunler:
            urun = self._urunler[urun_id]
            kategori = urun.kategori
            if kategori in ozet:
                ozet[kategori] += urun.miktar
            else:
                ozet[kategori] = urun.miktar
        return ozet

    # Stoğu tamamen tükenen ürünleri depodan siler ve silinen ID listesini döndürür
    def tukenen_urunleri_temizle(self):
        silinecek_idler = []
        for urun_id in self._urunler:
            if self._urunler[urun_id].miktar == 0:
                silinecek_idler.append(urun_id)
        for urun_id in silinecek_idler:
            del self._urunler[urun_id]
        return silinecek_idler


# Depo kapasite kurallarını, bölüm yerleşimini ve stok hareketlerini yönetir
class DepoServisi:
    # Depo havuzu ve varsayılan raf kapasitesi ile servisi başlatır
    def __init__(self, depo_repo, varsayilan_raf_kapasitesi=100):
        if not isinstance(depo_repo, DepoRepository):
            raise GecersizVeriHatasi("depo_repo DepoRepository içinde değil")
        self._depo_repo = depo_repo

        if isinstance(varsayilan_raf_kapasitesi, bool) or not isinstance(varsayilan_raf_kapasitesi, int) or varsayilan_raf_kapasitesi <= 0:
            raise GecersizVeriHatasi("Varsayılan raf kapasitesi pozitif tam sayı olmalı")
        self._varsayilan_raf_kapasitesi = varsayilan_raf_kapasitesi

        self._bolum_kapasiteleri = {}
        self._islem_gecmisi = []

    # Varsayılan raf kapasitesini döndürür
    @property
    def varsayilan_raf_kapasitesi(self):
        return self._varsayilan_raf_kapasitesi

    # Varsayılan raf kapasitesinin pozitif tam sayı olmasını sağlar
    @varsayilan_raf_kapasitesi.setter
    def varsayilan_raf_kapasitesi(self, yeni):
        if isinstance(yeni, bool) or not isinstance(yeni, int) or yeni <= 0:
            raise GecersizVeriHatasi("Yeni raf kapasitesi değeri pozitif tam sayı olmalı")
        self._varsayilan_raf_kapasitesi = yeni

    # Belirli bir depo bölümü için özel raf kapasitesi tanımlar
    def bolum_kapasitesi_tanimla(self, bolum, kapasite):
        temiz_bolum = Depo._metin_dogrula(bolum, "Bölüm").upper()
        if isinstance(kapasite, bool) or not isinstance(kapasite, int):
            raise GecersizVeriHatasi("Kapasite tam sayı olmalıdır.")
        Depo._sayi_dogrula(kapasite, "Kapasite")
        if kapasite <= 0:
            raise GecersizVeriHatasi("Kapasite pozitif tam sayı olmalıdır.")
        self._bolum_kapasiteleri[temiz_bolum] = kapasite

    # İlgili bölüm için tanımlı raf kapasitesini, yoksa varsayılan kapasiteyi döndürür
    def raf_kapasitesi_getir(self, bolum):
        temiz_bolum = Depo._metin_dogrula(bolum, "Bölüm").upper()
        return self._bolum_kapasiteleri.get(temiz_bolum, self._varsayilan_raf_kapasitesi)

    # Belirtilen bölüm ve raftaki ürünlerin toplam stok miktarını hesaplar
    def raftaki_toplam_miktar(self, bolum, raf):
        urunler = self._depo_repo.rafa_gore_filtrele(bolum, raf)
        toplam = 0
        for urun in urunler:
            toplam += urun.miktar
        return toplam

    # Belirtilen bölüm ve raftaki kalan boş kapasiteyi hesaplar
    def rafta_kalan_bosluk(self, bolum, raf):
        return self.raf_kapasitesi_getir(bolum) - self.raftaki_toplam_miktar(bolum, raf)

    # Ürünün tipine göre hedef depo bölümüne yerleştirilip yerleştirilemeyeceğini denetler
    def _bolum_uygunlugunu_dogrula(self, urun, hedef_bolum):
        temiz_bolum = Depo._metin_dogrula(hedef_bolum, "Bölüm").upper()
        if isinstance(urun, SogukZincirUrunu) and not temiz_bolum.startswith("SOGUK"):
            raise BolumUyumsuzluguHatasi("Soğuk zincir ürünleri yalnızca SOGUK bölümlerine yerleştirilebilir.")
        if isinstance(urun, TehlikeliMaddeUrunu) and not temiz_bolum.startswith("TEHLIKE"):
            raise BolumUyumsuzluguHatasi("Tehlikeli maddeler yalnızca TEHLIKE bölümlerine yerleştirilebilir.")
        if isinstance(urun, HassasUrun) and not temiz_bolum.startswith("HASSAS"):
            raise BolumUyumsuzluguHatasi("Hassas ürünler yalnızca HASSAS bölümlerine yerleştirilebilir.")

    # Ürünü bölüm uyumu ve raf kapasitesi kurallarını denetleyerek depoya ekler
    def urunu_depoya_yerlestir(self, urun):
        if not isinstance(urun, Depo):
            raise GecersizVeriHatasi("Geçerli bir depo ürünü verilmelidir.")

        self._bolum_uygunlugunu_dogrula(urun, urun.bolum)

        if urun.miktar > self.rafta_kalan_bosluk(urun.bolum, urun.raf):
            raise KapasiteAsimiHatasi("Raf kapasitesi yetersiz.")

        self._depo_repo.urun_ekle(urun)
        self._islem_gecmisi.append({"islem": "yerlestirme", "urun_id": urun.urun_id, "sku": urun.sku, "miktar": urun.miktar})

    # Raf kapasitesini aşmayacak şekilde mevcut ürünün stoğuna ekleme yapar
    def stoga_ekle(self, urun_id, adet):
        urun = self._depo_repo.id_ile_bul(urun_id)
        if urun is None:
            raise YetersizStokHatasi(f"'{urun_id}' ID'li ürün bulunamadı.")

        if isinstance(adet, bool) or not isinstance(adet, int) or adet <= 0:
            raise GecersizVeriHatasi("Urun adedi pozitif tam sayı olmalı")

        if adet > self.rafta_kalan_bosluk(urun.bolum, urun.raf):
            raise KapasiteAsimiHatasi("Raf kapasitesi yetersiz.")

        urun.stok_ekle(adet)
        self._islem_gecmisi.append({"islem": "stok_ekle", "urun_id": urun.urun_id, "sku": urun.sku, "miktar": adet})
        return urun.miktar

    # Belirtilen ürünün stoğundan talep edilen adedi düşer
    def stoktan_cikar(self, urun_id, adet):
        urun = self._depo_repo.id_ile_bul(urun_id)
        if urun is None:
            raise YetersizStokHatasi(f"'{urun_id}' ID'li ürün bulunamadı.")

        urun.stok_cikar(adet)
        self._islem_gecmisi.append({"islem": "stok_cikar", "urun_id": urun.urun_id, "sku": urun.sku, "miktar": adet})
        return urun.miktar

    # Ürünü bölüm uyumu ve hedef kapasitesini kontrol ederek başka rafa taşır
    def raf_transferi_yap(self, urun_id, yeni_bolum, yeni_raf):
        urun = self._depo_repo.id_ile_bul(urun_id)
        if urun is None:
            raise YetersizStokHatasi(f"'{urun_id}' ID'li ürün bulunamadı.")
        temiz_bolum = Depo._metin_dogrula(yeni_bolum, "Yeni bölüm").upper()
        temiz_raf = Depo._metin_dogrula(yeni_raf, "Yeni raf").upper()

        self._bolum_uygunlugunu_dogrula(urun, temiz_bolum)

        ayni_raf = urun.bolum.upper() == temiz_bolum and urun.raf.upper() == temiz_raf
        if not ayni_raf and urun.miktar > self.rafta_kalan_bosluk(temiz_bolum, temiz_raf):
            raise KapasiteAsimiHatasi("Hedef raf kapasitesi yetersiz.")

        eski_konum = f"{urun.bolum}-{urun.raf}"
        urun.bolum = temiz_bolum
        urun.raf = temiz_raf
        self._islem_gecmisi.append({"islem": "transfer", "urun_id": urun.urun_id, "eski_konum": eski_konum, "yeni_konum": f"{temiz_bolum}-{temiz_raf}"})

    # Verilen SKU ve adet listesinin stok ve sevkiyat koşullarına uygunluğunu denetler
    def toplu_sevkiyat_kontrolu(self, sevkiyat_listesi):
        if not isinstance(sevkiyat_listesi, (list, tuple)) or len(sevkiyat_listesi) == 0:
            raise GecersizVeriHatasi("Sevkiyat listesi boş olmayan bir liste olmalıdır.")

        uygunlar = []
        sorunlu = []

        for sku, adet in sevkiyat_listesi:
            if isinstance(adet, bool) or not isinstance(adet, int) or adet <= 0:
                raise GecersizVeriHatasi("Sevkiyat adedi pozitif tam sayı olmalıdır.")

            urun = self._depo_repo.sku_ile_bul(sku)
            if urun is None:
                sorunlu.append({"sku": sku, "sebep": "Ürün depoda bulunamadı."})
            elif urun.miktar < adet:
                sorunlu.append({"sku": sku, "sebep": "Yetersiz stok."})
            elif not urun.sevkiyat_uygun_mu(adet):
                sorunlu.append({"sku": sku, "sebep": "Ürün sevkiyat koşullarına uygun değil."})
            else:
                uygunlar.append(sku)

        return {
            "hazir_mi": len(sorunlu) == 0,
            "uygun_sayisi": len(uygunlar),
            "sorunlu_urunler": sorunlu,
        }

    # Belirtilen depo bölümündeki ürün çeşidi, toplam stok ve raf doluluk oranını hesaplar
    def bolum_doluluk_raporu(self, bolum):
        temiz_bolum = Depo._metin_dogrula(bolum, "Bölüm").upper()
        cesit_sayisi = 0
        toplam_miktar = 0
        raflar = set()

        for urun in self._depo_repo.tumunu_listele():
            if urun.bolum.upper() == temiz_bolum:
                cesit_sayisi += 1
                toplam_miktar += urun.miktar
                raflar.add(urun.raf)

        raf_kapasitesi = self.raf_kapasitesi_getir(temiz_bolum)
        toplam_kapasite = len(raflar) * raf_kapasitesi
        doluluk_orani = round((toplam_miktar / toplam_kapasite) * 100, 2) if toplam_kapasite > 0 else 0.0

        return {
            "bolum": temiz_bolum,
            "cesit_sayisi": cesit_sayisi,
            "toplam_miktar": toplam_miktar,
            "aktif_raf_sayisi": len(raflar),
            "doluluk_orani": doluluk_orani,
        }

    # Depoda gerçekleşen stok ve transfer işlemlerinin geçmiş listesini döndürür
    def islem_gecmisini_getir(self, limit=None):
        if limit is not None:
            if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
                raise GecersizVeriHatasi("Limit pozitif tam sayı olmalıdır.")
            return list(self._islem_gecmisi[-limit:])
        return list(self._islem_gecmisi)

    # İşlem geçmişi kayıtlarını belirtilen işlem türüne göre filtreleyerek döndürür
    def islem_tipine_gore_gecmis(self, islem_tipi):
        temiz_tip = Depo._metin_dogrula(islem_tipi, "İşlem tipi").lower()
        gecerli_tipler = ("yerlestirme", "stok_ekle", "stok_cikar", "transfer", "sayim_duzeltme")
        if temiz_tip not in gecerli_tipler:
            raise GecersizVeriHatasi("Geçersiz işlem tipi.")
        sonuc = []
        for kayit in self._islem_gecmisi:
            if kayit["islem"] == temiz_tip:
                sonuc.append(kayit)
        return sonuc

    # Birden fazla ürünü kuralları denetleyerek sırayla depoya yerleştirir
    def toplu_urun_yerlestir(self, urun_listesi):
        if not isinstance(urun_listesi, (tuple, list)) or len(urun_listesi) == 0:
            raise GecersizVeriHatasi("urun listesi bir liste ve ya tuple olmalı")
        yerlesen_sayisi = 0
        for urun in urun_listesi:
            self.urunu_depoya_yerlestir(urun)
            yerlesen_sayisi += 1
        return yerlesen_sayisi

    # Sözlük listesindeki ürün verilerini ilgili alt sınıflara dönüştürüp depoya yükler
    def sozluklerden_toplu_yukle(self, kayit_listesi):
        if not isinstance(kayit_listesi, (list, tuple)) or len(kayit_listesi) == 0:
            raise GecersizVeriHatasi("Kayıt listesi boş olmayan bir liste olmalıdır.")
        sinif_haritasi = {
            "standart": StandartUrun,
            "soguk": SogukZincirUrunu,
            "hassas": HassasUrun,
            "tehlikeli": TehlikeliMaddeUrunu,
        }
        eklenen_sayisi = 0
        for kayit in kayit_listesi:
            if not isinstance(kayit, dict) or "tip" not in kayit:
                raise GecersizVeriHatasi("Her kayıt 'tip' anahtarı içeren bir sözlük olmalıdır.")
            tip = Depo._metin_dogrula(kayit["tip"], "Ürün tipi").lower()
            if tip not in sinif_haritasi:
                raise GecersizVeriHatasi(f"Geçersiz ürün tipi: {tip}")
            urun = sinif_haritasi[tip].sozlukten_olustur(kayit)
            if tip == "standart" and "kritik_esik" in kayit:
                urun.kritik_esik = kayit["kritik_esik"]
            elif tip == "soguk":
                if "hedef_sicaklik" in kayit:
                    urun.hedef_sicaklik = kayit["hedef_sicaklik"]
                if "son_kullanma_tarihi" in kayit:
                    urun.son_kullanma_tarihi = kayit["son_kullanma_tarihi"]
            elif tip == "hassas" and "kirilganlik_seviyesi" in kayit:
                urun.kirilganlik_seviyesi = kayit["kirilganlik_seviyesi"]
            elif tip == "tehlikeli":
                if "tehlike_sinifi" in kayit:
                    urun.tehlike_sinifi = kayit["tehlike_sinifi"]
                if "havalandirma_gerekli" in kayit:
                    urun.havalandirma_gerekli = kayit["havalandirma_gerekli"]
            self.urunu_depoya_yerlestir(urun)
            eklenen_sayisi += 1
        return eklenen_sayisi

    # Fiili depo sayım listesini sistem stoklarıyla karşılaştırıp fark raporu döndürür
    def fiziksel_sayim_yap(self, sayim_listesi):
        if not isinstance(sayim_listesi, (list, tuple)) or len(sayim_listesi) == 0:
            raise GecersizVeriHatasi("Sayım listesi boş olmayan bir liste olmalıdır.")
        uyumlu_sayisi = 0
        farklar = []
        for sku, fiili_adet in sayim_listesi:
            temiz_sku = Depo._metin_dogrula(sku, "SKU")
            if isinstance(fiili_adet, bool) or not isinstance(fiili_adet, int) or fiili_adet < 0:
                raise GecersizVeriHatasi("Fiili adet 0 veya pozitif tam sayı olmalıdır.")
            urun = self._depo_repo.sku_ile_bul(temiz_sku)
            if urun is None:
                farklar.append({
                    "sku": temiz_sku,
                    "durum": "kayitsiz_urun",
                    "sistem_stok": 0,
                    "fiili_stok": fiili_adet,
                    "fark": fiili_adet,
                })
            else:
                fark = fiili_adet - urun.miktar
                if fark == 0:
                    uyumlu_sayisi += 1
                else:
                    farklar.append({
                        "sku": temiz_sku,
                        "urun_id": urun.urun_id,
                        "ad": urun.ad,
                        "sistem_stok": urun.miktar,
                        "fiili_stok": fiili_adet,
                        "fark": fark,
                    })
        return {
            "tam_uyumlu_mu": len(farklar) == 0,
            "uyumlu_sayisi": uyumlu_sayisi,
            "fark_listesi": farklar,
        }

    # Sayım farkı tespit edilen ürünün sistem stoğunu fiili miktara göre günceller
    def sayim_farki_duzelt(self, urun_id, fiili_adet):
        urun = self._depo_repo.id_ile_bul(urun_id)
        if urun is None:
            raise YetersizStokHatasi(f"'{urun_id}' ID'li ürün bulunamadı.")
        if isinstance(fiili_adet, bool) or not isinstance(fiili_adet, int) or fiili_adet < 0:
            raise GecersizVeriHatasi("Fiili adet 0 veya pozitif tam sayı olmalıdır.")
        eski_miktar = urun.miktar
        fark = fiili_adet - eski_miktar
        if fark > 0 and fark > self.rafta_kalan_bosluk(urun.bolum, urun.raf):
            raise KapasiteAsimiHatasi("Raf kapasitesi yetersiz.")
        urun.miktar = fiili_adet
        self._islem_gecmisi.append({
            "islem": "sayim_duzeltme",
            "urun_id": urun.urun_id,
            "sku": urun.sku,
            "eski_miktar": eski_miktar,
            "yeni_miktar": fiili_adet,
            "fark": fark,
        })
        return fark

    # Sevkiyat koşullarına uygun ve stoğu bulunan tüm ürünleri listeler
    def sevkiyata_hazir_urunler(self):
        hazirlar = []
        for urun in self._depo_repo.tumunu_listele():
            if urun.miktar > 0 and urun.sevkiyat_uygun_mu(1):
                hazirlar.append(urun)
        return hazirlar

    # Koşulları sağlamadığı için sevkiyata uygun olmayan ürünleri listeler
    def sevkiyat_engelli_urunler(self):
        engelliler = []
        for urun in self._depo_repo.tumunu_listele():
            if urun.miktar <= 0 or not urun.sevkiyat_uygun_mu(1):
                engelliler.append(urun)
        return engelliler

    # Depoda ürün bulunan tüm bölümlerin doluluk raporlarını liste halinde döndürür
    def tum_bolumlerin_ozeti(self):
        bolumler = []
        for urun in self._depo_repo.tumunu_listele():
            bolum = str(urun.bolum).upper()
            if bolum not in bolumler:
                bolumler.append(bolum)
        bolumler.sort()
        raporlar = []
        for bolum in bolumler:
            raporlar.append(self.bolum_doluluk_raporu(bolum))
        return raporlar

    # Deponun genel stok, kritik ürün ve sevkiyat uygunluk durumunu özet metin olarak döndürür
    def depo_genel_durum_metni(self):
        toplam_cesit = len(self._depo_repo)
        toplam_adet = self._depo_repo.toplam_stok_adedi()
        kritik_sayisi = len(self._depo_repo.kritik_stoklari_listele())
        hazir_sayisi = len(self.sevkiyata_hazir_urunler())
        engelli_sayisi = len(self.sevkiyat_engelli_urunler())
        return f"Depo Özeti -> Çeşit: {toplam_cesit}, Toplam Stok: {toplam_adet}, Kritik Ürün: {kritik_sayisi}, Sevkiyata Hazır: {hazir_sayisi}, Sevkiyat Engelli: {engelli_sayisi}"