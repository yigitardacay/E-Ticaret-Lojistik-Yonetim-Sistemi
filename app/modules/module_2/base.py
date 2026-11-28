from abc import ABC, abstractmethod
from datetime import datetime
from datetime import date
geçerli_durumlar = ("oluşturuldu", "onaylandı", "paketlendi", "iptal_edildi")
geçiş_kuralları= {"oluşturuldu": ("onaylandı", "iptal_edildi"),"onaylandı": ("paketlendi", "iptal_edildi"),"paketlendi": (),"iptal_edildi": (),}
# Sipariş sınıfları için soyut temel sınıftır
class SiparisTemel(ABC):
    # Temel sipariş alanlarını ve doğrulamaları yapar
    def __init__(self, sipariş_id, müşteri_adı, ürünler, sipariş_tarihi=None, durum="oluşturuldu"):
        self._sipariş_id = sipariş_id
        self._müşteri_adı = müşteri_adı
        self.ürünler = ürünler
        self.sipariş_tarihi = sipariş_tarihi if sipariş_tarihi is not None else date.today()
        self.durum = durum
        self._toplam_tutar = 0.0
        self.tutari_guncelle()
    #id yi getirir
    @property
    def sipariş_id(self):
        return self._sipariş_id
    #id yi kontrol edip günceller
    @sipariş_id.setter
    def sipariş_id(self, yeni_id):
        if not isinstance(yeni_id, str) or not yeni_id.strip():
            raise ValueError("Sipariş ID si bos olamaz.")
        self._sipariş_id = yeni_id.strip()
    # Müşteri adını getirir
    @property
    def müşteri_adı(self):
        return self._müşteri_adı
    # Müşteri adını kontrol edip günceller
    @müşteri_adı.setter
    def müşteri_adı(self, yeni_ad):
        if not isinstance(yeni_ad, str) or not yeni_ad.strip():
            raise ValueError("Musteri adi bos olamaz.")
        self._müşteri_adı = yeni_ad.strip()
