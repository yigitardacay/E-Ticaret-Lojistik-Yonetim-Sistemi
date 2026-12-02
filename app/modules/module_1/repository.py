from .base import Depo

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
    