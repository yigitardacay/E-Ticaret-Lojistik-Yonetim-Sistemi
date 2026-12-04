from .base import Depo
from .implementations import StandartUrun, SogukZincirUrunu, HassasUrun, TehlikeliMaddeUrunu

# Depodaki ürün nesnelerini bellekte saklayan ve temel CRUD işlemlerini yöneten sınıf
class DepoRepository:
    # Ürünlerin ID anahtarıyla tutulacağı boş depo sözlüğünü başlatır
    def __init__(self):
        self._urunler = {}

    # Geçerli bir depo ürününü ID ve SKU benzersizliğini kontrol ederek ekler
    def urun_ekle(self, urun):
        if not isinstance(urun, Depo):
            raise ValueError("Sadece Depo sınıfından türeyen ürünler eklenebilir.")
        if urun.urun_id in self._urunler:
            raise ValueError(f"'{urun.urun_id}' ID'li ürün zaten kayıtlı.")
        if self.sku_ile_bul(urun.sku) is not None:
            raise ValueError(f"'{urun.sku}' SKU kodlu ürün zaten kayıtlı.")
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
            raise ValueError(f"'{urun_id}' ID'li ürün bulunamadı.")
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
    def kategoriye_gore_filtrele(self,kategori):
        if isinstance(kategori,bool) or not isinstance(kategori,str) or not kategori.strip():
            raise ValueError("Kategori değeri boş olmayan metin olmalı")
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
            raise ValueError("Bölüm ve raf boş olmayan metin olmalı")
        sonuc = []
        for urun_id in self._urunler:
            urun = self._urunler[urun_id]
            if urun.bolum == bolum.strip() and urun.raf == raf.strip():
                sonuc.append(urun)
        return sonuc

    # Stok durumuna göre ürünleri listeler
    def stok_durumuna_gore_filtrele(self,durum):
        if durum not in ("in_stock", "low_stock", "out_of_stock"):
            raise ValueError("Geçersiz stok durumu")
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
    def stok_var_mi(self,stok_kodu,adet):
        if isinstance(adet, bool) or not isinstance(adet, int) or adet <= 0:
            raise ValueError("Adet pozitif tam sayı olmalıdır.")
        urun=self.sku_ile_bul(stok_kodu)
        if urun is None:
            return False
        return urun.miktar >= adet

    # Sipariş onaylandığında ilgili SKU kodlu ürünün stoğundan belirtilen adedi düşer
    def stok_azalt(self,stok_kodu,adet):
        urun=self.sku_ile_bul(stok_kodu)
        if urun is None:
            raise ValueError(f"'{stok_kodu}' SKU kodlu ürün bulunamadı")
        return urun.stok_cikar(adet)

    # Sipariş iptal edildiğinde ilgili SKU kodlu ürünün stoğuna belirtilen adedi geri ekler
    def stok_artir(self,stok_kodu,adet):
        urun=self.sku_ile_bul(stok_kodu)
        if urun is None:
            raise ValueError(f"'{stok_kodu}' SKU kodlu ürün bulunamadı.")
        return urun.stok_ekle(adet)

# Depo kapasite kurallarını, bölüm yerleşimini ve stok hareketlerini yönetir
class DepoServisi:
    # Depo havuzu ve varsayılan raf kapasitesi ile servisi başlatır
    def __init__(self,depo_repo,varsayilan_raf_kapasitesi=100):
        if not isinstance(depo_repo,DepoRepository):
            raise ValueError("depo_repo DepoRepository içinde değil")
        self._depo_repo=depo_repo

        if isinstance(varsayilan_raf_kapasitesi,bool) or not isinstance(varsayilan_raf_kapasitesi,int) or varsayilan_raf_kapasitesi <= 0:
            raise ValueError("Varsayılan raf kapasitesi pozitif tam sayı olmalı")
        self._varsayilan_raf_kapasitesi=varsayilan_raf_kapasitesi

        self._bolum_kapasiteleri = {}
        self._islem_gecmisi = []

    # Varsayılan raf kapasitesini döndürür
    @property
    def varsayilan_raf_kapasitesi(self):
        return self._varsayilan_raf_kapasitesi

    # Varsayılan raf kapasitesinin pozitif tam sayı olmasını sağlar
    @varsayilan_raf_kapasitesi.setter
    def varsayilan_raf_kapasitesi(self,yeni):
        if isinstance(yeni,bool) or not isinstance(yeni,int) or yeni <= 0:
            raise ValueError("Yeni raf kapasitesi değeri pozitif tam sayı olmalı")
        self._varsayilan_raf_kapasitesi = yeni

    # Belirli bir depo bölümü için özel raf kapasitesi tanımlar
    def bolum_kapasitesi_tanimla(self, bolum, kapasite):
        temiz_bolum = Depo._metin_dogrula(bolum, "Bölüm").upper()
        if isinstance(kapasite, bool) or not isinstance(kapasite, int):
            raise ValueError("Kapasite tam sayı olmalıdır.")
        Depo._sayi_dogrula(kapasite, "Kapasite")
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

    # Ürünü bölüm uyumu ve raf kapasitesi kurallarını denetleyerek depoya ekler
    def urunu_depoya_yerlestir(self, urun):
        if not isinstance(urun, Depo):
            raise ValueError("Geçerli bir depo ürünü verilmelidir.")
        
        if isinstance(urun, SogukZincirUrunu) and not urun.bolum.upper().startswith("SOGUK"):
            raise ValueError("Soğuk zincir ürünleri yalnızca SOGUK bölümlerine yerleştirilebilir.")
        
        if isinstance(urun, TehlikeliMaddeUrunu) and not urun.bolum.upper().startswith("TEHLIKE"):
            raise ValueError("Tehlikeli maddeler yalnızca TEHLIKE bölümlerine yerleştirilebilir.")

        if isinstance(urun, HassasUrun) and not urun.bolum.upper().startswith("HASSAS"):
            raise ValueError("Hassas ürünler yalnızca HASSAS bölümlerine yerleştirilebilir.")

        if urun.miktar > self.rafta_kalan_bosluk(urun.bolum, urun.raf): 
            raise ValueError("Raf kapasitesi yetersiz.")
        
        else:
            self._depo_repo.urun_ekle(urun)
            self._islem_gecmisi.append({"islem": "yerlestirme", "urun_id": urun.urun_id, "sku": urun.sku, "miktar": urun.miktar})

    # Raf kapasitesini aşmayacak şekilde mevcut ürünün stoğuna ekleme yapar
    def stoga_ekle(self, urun_id, adet):
        urun = self._depo_repo.id_ile_bul(urun_id)
        if urun is None:
            raise ValueError(f"'{urun_id}' ID'li ürün bulunamadı.")
        
        if isinstance(adet, bool) or not isinstance(adet, int) or adet <= 0:
            raise ValueError("Urun adedi pozitif tam sayı olmalı")

        if adet > self.rafta_kalan_bosluk(urun.bolum, urun.raf):
            raise ValueError("Raf kapasitesi yetersiz.")
        
        urun.stok_ekle(adet)
        self._islem_gecmisi.append({"islem": "stok_ekle", "urun_id": urun.urun_id, "sku": urun.sku, "miktar": adet})
        return urun.miktar

    # Belirtilen ürünün stoğundan talep edilen adedi düşer
    def stoktan_cikar(self, urun_id, adet):
        urun = self._depo_repo.id_ile_bul(urun_id)
        if urun is None:
            raise ValueError(f"'{urun_id}' ID'li ürün bulunamadı.")
        
        kalan = urun.stok_cikar(adet)
        self._islem_gecmisi.append({"islem": "stok_cikar", "urun_id": urun.urun_id, "sku": urun.sku, "miktar": adet})
        return kalan

    # Ürünü bölüm uyumu ve hedef kapasitesini kontrol ederek başka rafa taşır
    def raf_transferi_yap(self, urun_id, yeni_bolum, yeni_raf):
        urun = self._depo_repo.id_ile_bul(urun_id)
        if urun is None:
            raise ValueError(f"'{urun_id}' ID'li ürün bulunamadı.")
        temiz_bolum = Depo._metin_dogrula(yeni_bolum, "Yeni bölüm")
        temiz_raf = Depo._metin_dogrula(yeni_raf, "Yeni raf")

        if isinstance(urun, SogukZincirUrunu) and not temiz_bolum.upper().startswith("SOGUK"):
            raise ValueError("Soğuk zincir ürünleri yalnızca SOGUK bölümlerine yerleştirilebilir.")
        if isinstance(urun, TehlikeliMaddeUrunu) and not temiz_bolum.upper().startswith("TEHLIKE"):
            raise ValueError("Tehlikeli maddeler yalnızca TEHLIKE bölümlerine yerleştirilebilir.")
        if isinstance(urun, HassasUrun) and not temiz_bolum.upper().startswith("HASSAS"):
            raise ValueError("Hassas ürünler yalnızca HASSAS bölümlerine yerleştirilebilir.")

        if urun.miktar > self.rafta_kalan_bosluk(temiz_bolum, temiz_raf):
            raise ValueError("Hedef raf kapasitesi yetersiz.")

        eski_konum = f"{urun.bolum}-{urun.raf}"
        urun.bolum = temiz_bolum
        urun.raf = temiz_raf
        self._islem_gecmisi.append({"islem": "transfer", "urun_id": urun.urun_id, "eski_konum": eski_konum, "yeni_konum": f"{temiz_bolum}-{temiz_raf}"})

    # Verilen SKU ve adet listesinin stok ve sevkiyat koşullarına uygunluğunu denetler
    def toplu_sevkiyat_kontrolu(self, sevkiyat_listesi):
        if not isinstance(sevkiyat_listesi, (list, tuple)) or len(sevkiyat_listesi) == 0:
            raise ValueError("Sevkiyat listesi boş olmayan bir liste olmalıdır.")

        uygunlar = []
        sorunlu = []

        for sku, adet in sevkiyat_listesi:
            if isinstance(adet, bool) or not isinstance(adet, int) or adet <= 0:
                raise ValueError("Sevkiyat adedi pozitif tam sayı olmalıdır.")

            urun = self._depo_repo.sku_ile_bul(sku)
            if urun is None:
                sorunlu.append({"sku": sku, "sebep": "Ürün depoda bulunamadı."})
            elif urun.miktar < adet:
                sorunlu.append({"sku": sku, "sebep": "Yetersiz stok."})
            elif not urun.sevkiyat_uygun_mu():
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
                raise ValueError("Limit pozitif tam sayı olmalıdır.")
            return list(self._islem_gecmisi[-limit:])
        return list(self._islem_gecmisi)              