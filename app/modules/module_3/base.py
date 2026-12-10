# Soyut temel sınıf (ABC) ve soyut metot tanımlamaları için gerekli modül
from abc import ABC,abstractmethod
# Taşıma limitleri, yasaklı ürünler ve geçerli durum listesini içeren sabit sınıfı
from .constants import TasimaLimitleri
# Kargo işlemleri sırasında fırlatılacak özel hata (istisna) sınıfları
from .exceptions import (BelgeVeKimlikHatasi,DurumGecisHatasi,FizikselLimitHatasi,MaliLimitHatasi,YasakliUrunHatasi)

class Gonderi(ABC):
  _toplam_gonderi_sayisi=0
  def __init__(self,takip_no,siparis_no,gonderici_tipi,kimlik_no,alici_ad,varis_ili,agirlik_kg,en_cm,boy_cm,yukseklik_cm,beyan_degeri_tl,icerik_kategorsi,irsaliye_no=None):
    self._takip_no = takip_no.strip().upper()
    self._siparis_no = siparis_no.strip().upper()
    self._gonderici_tipi = gonderici_tipi.strip().upper()
    self._alici_ad = alici_ad.strip()
    self._varis_ili = varis_ili.strip().title()
    self._durum = "HAZIRLANIYOR"
    self._hareketler = []
    self._feragat_onayli = False
    self.icerik_kategorisi=icerik_kategorsi
    self.kimlik_no=kimlik_no
    self.irsaliye_no=irsaliye_no
    self.beyan_degeri_tl=beyan_degeri_tl
    self.olculeri_ayarla(agirlik_kg,en_cm,boy_cm,yukseklik_cm)
    self._hareket_kaydet("Gonderi kaydi Olusturuldu")
    Gonderi._toplam_gonderi_sayisi+=1

  @property
  def takip_no(self):
    return self._takip_no
  @property
  def siparis_no(self):
    return self._siparis_no
  @property
  def alici_ad(self):
    return self._alici_ad
  @property
  def varis_ili(self):
    return self._varis_ili   
  @property
  def durum(self):
   return self._durum
  @property
  def agirlik_kg(self):
    return self._agirlik_kg
  @property
  def desi(self):
    return self._desi
  @property
  def ucretlendirme_birimi(self):
    if self._agirlik_kg>=self._desi:
      return self.agirlik_kg
    return self._desi 
  @property
  def beyan_degeri_tl(self):
    return self._beyan_degeri_tl
  @beyan_degeri_tl.setter
  def beyan_degeri_tl(self,deger):
    if deger<0:
      raise MaliLimitHatasi("Beyan değeri negatif olamaz.", self.takip_no)
    if deger>TasimaLimitleri.MAX_BEYAN_DEGERI_TL:
      raise ValueError(f"Beyan değeri {TasimaLimitleri.MAX_BEYAN_DEGERI_TL} TL'den fazla olamaz.",self.takip_no)
    self._beyan_degeri_tl = deger
  @property
  def icerik_kategorisi(self):
    return self._icerik_kategorisi
  @icerik_kategorisi.setter
  def icerik_kategorisi(self,kategori):
    temiz=kategori.strip().lower()
    if temiz in TasimaLimitleri.Yasakli_Urunler:
      raise YasakliUrunHatasi(f"{temiz} Kategorisindeki urunler tasınamaz",self.takip_no)
    self._icerik_kategorisi=temiz
  @property
  def kimlik_no(self):
    return self._kimlik_no
  @kimlik_no.setter
  def kimlik_no(self,deger):
    tckn=deger.strip()
    if self._gonderici_tipi=="BIREYSEL":
      if not self.tckn_dogrula(tckn):
        raise BelgeVeKimlikHatasi("Gecersiz TCKN girildi.",self.takip_no)
    elif self._gonderici_tipi=="KURUMSAL":
      if not(tckn.isdigit() and len(tckn)==10):
        raise BelgeVeKimlikHatasi("Kurumsal VKN 10 haneli olmalıdır.", self._takip_no)
    else:
      raise BelgeVeKimlikHatasi("Geçersiz gonderici tipi.", self._takip_no)
    self._kimlik_no=tckn
  @property
  def irsaliye_no(self):
    return self._irsaliye_no
  @irsaliye_no.setter
  def irsaliye_no(self,belge_no):
    if self._gonderici_tipi=="KURUMSAL":
      if not belge_no or len(belge_no.strip())<6:
        raise BelgeVeKimlikHatasi("Kurumsal gönderilerde en az 6 haneli irsaliye no zorunludur.", self.takip_no)
    if belge_no:
      self._irsaliye_no=belge_no.strip().upper()
    else:
      self._irsaliye_no=None
  def olculeri_ayarla(self, agirlik_kg, en_cm, boy_cm, yukseklik_cm):
    if not isinstance(agirlik_kg, (int, float)) or isinstance(agirlik_kg, bool):
        raise TypeError("Ağırlık değeri sayısal (int veya float) olmalıdır.")
    if not isinstance(en_cm, (int, float)) or isinstance(en_cm, bool):
        raise TypeError("En (cm) değeri sayısal (int veya float) olmalıdır.")
    if not isinstance(boy_cm, (int, float)) or isinstance(boy_cm, bool):
        raise TypeError("Boy (cm) değeri sayısal (int veya float) olmalıdır.")
    if not isinstance(yukseklik_cm, (int, float)) or isinstance(yukseklik_cm, bool):
        raise TypeError("Yükseklik (cm) değeri sayısal (int veya float) olmalıdır.")
    if agirlik_kg <= 0 or en_cm <= 0 or boy_cm <= 0 or yukseklik_cm <= 0:
        raise ValueError("Ağırlık ve boyutlar sıfırdan büyük olmalıdır.")
    hesaplanan_desi = self.desi_hesapla(en_cm, boy_cm, yukseklik_cm)
    en_uzun_kenar = max(en_cm, boy_cm, yukseklik_cm)
    self.limitleri_kontrol_et(self._takip_no, agirlik_kg, hesaplanan_desi, en_uzun_kenar)

    self._agirlik_kg = float(agirlik_kg)
    self._en_cm = float(en_cm)
    self._boy_cm = float(boy_cm)
    self._yukseklik_cm = float(yukseklik_cm)
    self._desi = float(hesaplanan_desi)
  def feragatname_onayla(self):
     self._feragat_onayli=True
     self._hareket_kaydet("Sorumluluk feragatnamesi onaylandi.")
  def durum_degistir(self,yeni_durum,aciklama=""):
     yeni=yeni_durum.strip().upper()
     if yeni not in TasimaLimitleri.Gecerli_Durumlar:
       raise DurumGecisHatasi(f"Geçersiz kargo durumu: {yeni}", self._takip_no)
     if self._durum=="TESLIM_EDILDI":
       raise DurumGecisHatasi("Teslim edilmiş kargonun durumu değiştirilemez.", self._takip_no)
     self._durum=yeni
     mesaj=f"Yeni durum:{yeni}"
     if aciklama:
       mesaj=f"{mesaj}-{aciklama}"
     self._hareket_kaydet(mesaj)
  def _hareket_kaydet(self, metin):
    sira = len(self._hareketler) + 1
    self._hareketler.append(f"{sira}. Adım: {metin}")
  def hareket_gecmisi(self):
     return list(self._hareketler)
  @staticmethod
  def desi_hesapla(en_cm,boy_cm,yukseklik_cm):
     return round((en_cm*boy_cm*yukseklik_cm)/3000,2)
  @staticmethod
  def tckn_dogrula(tckn):
     if not (tckn.isdigit() and len (tckn)==11 and tckn[0]!="0"):
       return False
     rakamlar = [int(x) for x in tckn]
     tek_toplam = rakamlar[0] + rakamlar[2] + rakamlar[4] + rakamlar[6] + rakamlar[8]
     cift_toplam = rakamlar[1] + rakamlar[3] + rakamlar[5] + rakamlar[7]
     hane10 = ((tek_toplam * 7) - cift_toplam) % 10
     hane11 = sum(rakamlar[:10]) % 10
     return rakamlar[9] == hane10 and rakamlar[10] == hane11 #Burada TCKN nasıl kontrol edilir bilmediğim için yapay zekadan aldım
  @classmethod
  def limitleri_kontrol_et(cls, takip_no, agirlik_kg, desi, maks_uzunluk_cm):
     if agirlik_kg>TasimaLimitleri.MAKS_AGIRLIK_KG:
       raise FizikselLimitHatasi("30 kg agirlik siniri asildi:",takip_no)
     if desi > TasimaLimitleri.MAKS_DESI:
        raise FizikselLimitHatasi("40 desi hacim sınırı aşıldı.", takip_no)
     if maks_uzunluk_cm > TasimaLimitleri.MAKS_UZUNLUK_CM:
        raise FizikselLimitHatasi("120 cm uzunluk sınırı aşıldı.", takip_no)
  @classmethod
  def toplam_gonderi_sayisi(cls):
     return cls._toplam_gonderi_sayisi
  @abstractmethod
  def kabul_sartlarini_denetle(self):
     pass
  @abstractmethod
  def teslimat_suresi_saat(self):
     pass
   
  @abstractmethod
  def teslimat_suresi_saat(self):
     pass
   
