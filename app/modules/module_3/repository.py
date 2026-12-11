from .exceptions import KargoHatasi, KayitBulunamadiHatasi


class KargoRepository:
    def __init__(self):
        self._kayitlar = {}

    def ekle(self, gonderi):
        if gonderi.takip_no in self._kayitlar:
            raise KargoHatasi("Bu takip numarasÄ± zaten kayÄ±tlÄ±.", gonderi.takip_no)
        self._kayitlar[gonderi.takip_no] = gonderi

    def bul(self, takip_no):
        temiz = takip_no.strip().upper()
        if temiz not in self._kayitlar:
            raise KayitBulunamadiHatasi("Kargo kaydÄ± bulunamadÄ±.", temiz)
        return self._kayitlar[temiz]

    def var_mi(self, takip_no):
        temiz = takip_no.strip().upper()
        if temiz in self._kayitlar:
            return True
        return False

    def siparise_gore_getir(self, siparis_no):
        temiz = siparis_no.strip().upper()
        sonuc = []
        for gonderi in self._kayitlar.values():
            if gonderi.siparis_no == temiz:
                sonuc.append(gonderi)
        return sonuc

    def duruma_gore_getir(self, durum):
        hedef = durum.strip().upper()
        sonuc = []
        for gonderi in self._kayitlar.values():
            if gonderi.durum == hedef:
                sonuc.append(gonderi)
        return sonuc

    def sehre_gore_getir(self, varis_ili):
        hedef = varis_ili.strip().title()
        sonuc = []
        for gonderi in self._kayitlar.values():
            if gonderi.varis_ili == hedef:
                sonuc.append(gonderi)
        return sonuc

    def ture_gore_getir(self, sinif_adi):
        sonuc = []
        for gonderi in self._kayitlar.values():
            if gonderi.__class__.__name__ == sinif_adi:
                sonuc.append(gonderi)
        return sonuc

    def kimlige_gore_getir(self, kimlik_no):
        temiz = kimlik_no.strip()
        sonuc = []
        for gonderi in self._kayitlar.values():
            if gonderi.kimlik_no == temiz:
                sonuc.append(gonderi)
        return sonuc

    def kategoriye_gore_getir(self, kategori):
        hedef = kategori.strip().lower()
        sonuc = []
        for gonderi in self._kayitlar.values():
            if gonderi.icerik_kategorisi == hedef:
                sonuc.append(gonderi)
        return sonuc

    def alici_adina_gore_ara(self, aranan_metin):
        hedef = aranan_metin.strip().lower()
        sonuc = []
        for gonderi in self._kayitlar.values():
            if hedef in gonderi.alici_ad.lower():
                sonuc.append(gonderi)
        return sonuc

    def agirlik_araligina_gore_getir(self, min_kg, max_kg):
        sonuc = []
        for gonderi in self._kayitlar.values():
            if gonderi.agirlik_kg >= min_kg and gonderi.agirlik_kg <= max_kg:
                sonuc.append(gonderi)
        return sonuc

    def yuksek_degerli_kargolari_getir(self, sinir_tl):
        sonuc = []
        for gonderi in self._kayitlar.values():
            if gonderi.beyan_degeri_tl >= sinir_tl:
                sonuc.append(gonderi)
        return sonuc

    def duruma_gore_say(self, durum):
        hedef = durum.strip().upper()
        sayac = 0
        for gonderi in self._kayitlar.values():
            if gonderi.durum == hedef:
                sayac = sayac + 1
        return sayac

    def sehre_gore_say(self, varis_ili):
        hedef = varis_ili.strip().title()
        sayac = 0
        for gonderi in self._kayitlar.values():
            if gonderi.varis_ili == hedef:
                sayac = sayac + 1
        return sayac

    def hepsini_getir(self):
        return list(self._kayitlar.values())

    def kayit_sayisi(self):
        return len(self._kayitlar)

    def sil(self, takip_no):
        temiz = takip_no.strip().upper()
        if temiz not in self._kayitlar:
            raise KayitBulunamadiHatasi("Silinecek kargo bulunamadÄ±.", temiz)
        del self._kayitlar[temiz]

    def tumunu_temizle(self):
        self._kayitlar.clear()

