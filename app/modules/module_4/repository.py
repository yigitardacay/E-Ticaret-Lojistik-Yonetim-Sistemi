from app.modules.module_4.base import TemelIadeTalebi
from app.modules.module_4.exceptions import (GecersizIadeVerisiHatasi, IadeBulunamadiHatasi, MukerrerIadeHatasi)
from datetime import datetime

# İade taleplerini bellekte yöneten ve filtreleyen depo sınıfı.
class IadeDeposu:
    
    # IadeDeposu'nu başlatır.
    def __init__(self):
        self._iadeler = {}
        self._islem_gecmisi = []
    
    # Depo üzerinde yapılan işlemi tarih bilgisiyle geçmişe kaydeder.
    def _gecmis_kaydi_ekle(self, islem_turu, iade_id, aciklama):
        kayit = {"tarih": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "islem": islem_turu, "iade_id": iade_id, "aciklama": aciklama}
        self._islem_gecmisi.append(kayit)
        
    # İade talebini doğrulayarak self._iadeler'e ekler.
    def ekle(self, iade_talebi):
        if not isinstance(iade_talebi, TemelIadeTalebi):
            raise GecersizIadeVerisiHatasi("Sadece TemelIadeTalebi nesneleri eklenebilir.", alan="ekle")
        if iade_talebi.iade_id in self._iadeler:
            raise MukerrerIadeHatasi(iade_talebi.iade_id)
        self._iadeler[iade_talebi.iade_id] = iade_talebi
        self._gecmis_kaydi_ekle("EKLEME", iade_talebi.iade_id, "İade talebi eklendi.")
    
    # İade talebini siler. İade talebi ID'si yoksa False varsa silip True döndürür.
    def sil(self, iade_id):
        if iade_id not in self._iadeler:
            return False
        del self._iadeler[iade_id]
        self._gecmis_kaydi_ekle("SILME", iade_id, "İade talebi silindi.")
        return True
    
    # İade durumunu günceller.
    def guncelle(self, iade_talebi):
        if not isinstance(iade_talebi, TemelIadeTalebi):
            raise GecersizIadeVerisiHatasi("Sadece TemelIadeTalebi nesneleri güncellenebilir.", alan="guncelle")
        if iade_talebi.iade_id not in self._iadeler:
            raise IadeBulunamadiHatasi(iade_talebi.iade_id)
        self._iadeler[iade_talebi.iade_id] = iade_talebi
        self._gecmis_kaydi_ekle("GUNCELLEME", iade_talebi.iade_id, "İade talebi güncellendi.")    
    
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
    
    # Müşteriye göre filtreler ve döndürür.
    def musteriye_gore_filtrele(self, musteri_id):
        eslesenler = []
        for iade in self._iadeler.values():   
            if iade.musteri_id == musteri_id:
                eslesenler.append(iade)
        return eslesenler
    
    # Türe göre filtreleme yapar ve döndürür.
    def ture_gore_filtrele(self, iade_turu):
        eslesenler = []
        for iade in self._iadeler.values():   
            if iade.iade_turu_getir() == iade_turu:
                eslesenler.append(iade)
        return eslesenler
    
    # Tutara göre filtreler, kontrollerini yapıp döndürür.
    def tutara_gore_filtrele(self, tutar):
        if isinstance(tutar, bool) or not isinstance(tutar, (int, float)) or tutar <=0:
            raise GecersizIadeVerisiHatasi("Tutar 0'dan büyük bir sayı olmalıdır.", alan="tutar")
        eslesenler = []
        for iade in self._iadeler.values():   
            if iade.tutar >= tutar:
                eslesenler.append(iade)
        return eslesenler
    
    # Detaylı filtreleme yapar, kontrollerini yapıp döndürür.
    def gelismis_filtrele(self, musteri_id=None, durum=None, iade_turu=None, tutar=None):
        if tutar is not None and (isinstance(tutar, bool) or not isinstance(tutar, (int,float)) or tutar <= 0):
            raise GecersizIadeVerisiHatasi("Tutar 0'dan büyük bir sayı olmalıdır.", alan="tutar")
        eslesenler = []
        for iade in self._iadeler.values():
            if musteri_id is not None and iade.musteri_id != musteri_id:
                continue
            if durum is not None and iade.durum != durum:
                continue
            if iade_turu is not None and iade.iade_turu_getir() != iade_turu:
                continue
            if tutar is not None and iade.tutar < tutar:
                continue
            eslesenler.append(iade)
        return eslesenler
    
    # İşlem geçmişini liste halinde döndürür.
    def islem_gecmisini_getir(self):
        return list(self._islem_gecmisi)
    
    # İade ID var mı diye kontrol eder ve döndürür.
    def var_mi(self, iade_id):
        return iade_id in self._iadeler
    
    # Toplam kayıt sayısını döndürür.
    def toplam_kayit_sayisi(self):
        return len(self._iadeler)
    
    # Durum dağılımını yapar ve döndürür.
    def durum_dagilimi(self):
        dagilim = {}
        for iade in self._iadeler.values():
            durum = iade.durum   
            if durum in dagilim:
                dagilim[durum] +=1
            else:
                dagilim[durum] = 1
        return dagilim
    
    # Tür dağılımını yapar ve döndürür.
    def tur_dagilimi(self):
        dagilim = {}
        for iade in self._iadeler.values():
            tur = iade.iade_turu_getir()
            if tur in dagilim:
                dagilim[tur] +=1
            else:
                dagilim[tur] = 1
        return dagilim
    
    # İade taleplerini sözlüğe çevirir.
    def tumunu_sozluge_cevir(self):
        liste = []
        for iade in self._iadeler.values():
            liste.append(iade.sozluge_cevir())
        return liste
    
    # Tüm iade kayıtlarını temizler ve işlem geçmişine kaydeder.
    def temizle(self):
        silinen_adet = len(self._iadeler)
        self._iadeler.clear()
        self._gecmis_kaydi_ekle("TEMIZLEME", "TUMU", f"{silinen_adet} adet kayıt silindi.")
    
    # Tümünü döndürür
    def tumunu_getir(self):
        return list(self._iadeler.values())
