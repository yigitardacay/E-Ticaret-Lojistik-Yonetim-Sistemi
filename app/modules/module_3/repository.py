from .exceptions import KargoHatasi, KayitBulunamadiHatasi

class KargoRepository:
    def __init__(self):
        self._kayitlar = {}
    def ekle(self, gonderi):
        if gonderi.takip_no in self._kayitlar:
            raise KargoHatasi("Bu takip numarası zaten sistemde kayıtlı.", gonderi.takip_no)
        self._kayitlar[gonderi.takip_no] = gonderi
    def bul(self, takip_no):
        temiz = takip_no.strip().upper()
        if temiz not in self._kayitlar:
            raise KayitBulunamadiHatasi("Kargo kaydı bulunamadı.", temiz)
        return self._kayitlar[temiz]
    def duruma_gore_getir(self, durum):
        aradigimiz = durum.strip().upper()
        sonuc = []
        for gonderi in self._kayitlar.values():
            if gonderi.durum == aradigimiz:
                sonuc.append(gonderi)
        return sonuc
    def hepsini_getir(self):
        return list(self._kayitlar.values())
    def sil(self, takip_no):
        temiz = takip_no.strip().upper()
        if temiz not in self._kayitlar:
            raise KayitBulunamadiHatasi("Silinecek kargo bulunamadı.", temiz)
        del self._kayitlar[temiz]
