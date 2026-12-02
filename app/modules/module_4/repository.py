from app.modules.module_4.base import TemelIadeTalebi
class IadeDeposu:
    
    # IadeDeposu'nu başlatır.
    def __init__(self):
        self._iadeler = {}
    
    # İade talebini doğrulayarak self._iadeler'e ekler.
    def ekle(self, iade):
        if not isinstance(iade, TemelIadeTalebi):
            raise TypeError("Sadece TemelIadeTalebi nesneleri eklenebilir.")
        if iade.iade_id in self._iadeler:
            raise ValueError("Bu ID ile zaten bir iade talebi var.")
        self._iadeler[iade.iade_id] = iade
    
    # İade talebini siler. İade talebi ID'si yoksa False varsa silip True döndürür.
    def sil(self, iade_id):
        if iade_id not in self._iadeler:
            return False
        del self._iadeler[iade_id]
        return True
    
    # İade durumunu günceller.
    def guncelle(self, iade):
        if not isinstance(iade, TemelIadeTalebi):
            raise TypeError("Sadece TemelIadeTalebi nesneleri güncellenebilir.")
        if iade.iade_id not in self._iadeler:
            raise ValueError("Böyle bir ID yok!")
        self._iadeler[iade.iade_id] = iade
    
    # ID ile iade talebini bulmayı sağlar
    def id_ile_bul(self, iade_id):
        return self._iadeler.get(iade_id)
    
    # Siparişe göre eşleşenleri filtreleyip eslesen listesine ekleyip döndürür.
    def siparise_gore_filtrele(self, siparis_id):
        eslesenler = []
        for iade in self._iadeler.values():
            if iade.siparis_id == siparis_id:
                eslesenler.append(iade)
        return eslesenler
    
    # Duruma göre eşleşenleri filtreleyip eslesen listesine ekleyip döndürür.
    def duruma_gore_filtrele(self, durum):
        eslesenler = []
        for iade in self._iadeler.values():
            if iade.durum == durum:
                eslesenler.append(iade)
        return eslesenler
    
    # Tümünü döndürür
    def tumunu_getir(self):
        return list(self._iadeler.values())
