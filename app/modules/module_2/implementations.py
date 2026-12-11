from datetime import date
from .base import SiparisKalemi, SiparisTaban, StokArayuzuTaban
# Standart teslimatlı sipariş türünü oluşturur
class StandartSiparis(SiparisTaban):
    # Standart siparişi teslimat süresi ve kargo ücretiyle oluşturur
    def __init__(self, siparis_no, musteri_adi, urunler, siparis_tarihi=None, teslimat_gunu=5, kargo_ucreti=0.0):
        super().__init__(siparis_no, musteri_adi, urunler, siparis_tarihi, kargo_ucreti)
        self.teslimat_gunu = teslimat_gunu
    # Teslimat süresini gün olarak döndürür
    @property
    def teslimat_gunu(self):
        return self._teslimat_gunu
    # Teslimat süresinin pozitif tam sayı olmasını sağlar
    @teslimat_gunu.setter
    def teslimat_gunu(self, deger):
        if isinstance(deger, bool) or not isinstance(deger, int) or deger <= 0:
            raise ValueError("Teslimat süresi pozitif tam sayı olmalıdır.")
        self._teslimat_gunu = deger
    # Standart siparişte ek ücret veya indirim yoktur
    def ek_tutar_hesapla(self):
        return 0.0
    # Standart teslimat süresini verir
    def tahmini_teslimat_gunu_getir(self):
        return self._teslimat_gunu
    # Standart teslimatın açıklamasını verir
    def teslimat_aciklamasi_getir(self):
        return f"standart teslimat {self._teslimat_gunu} gün"
    # Tür adını verir
    def siparis_turu_getir(self):
        return "standart"
    # Standart siparişe özgü alanları verir
    def _ek_alanlar(self):
        return {"teslimat_gunu": self._teslimat_gunu}
    # Sözlükten standart sipariş parametrelerini okur
    @classmethod
    def _ek_alanlari_sozlukten_oku(cls, veri):
        return {"teslimat_gunu": veri.get("teslimat_gunu", 5)}
# Hızlı teslimatlı ve ek ücretli sipariş türü
class HizliSiparis(SiparisTaban):
    # Hızlı siparişi hızlı teslimat ücretiyle oluşturur
    def __init__(self, siparis_no, musteri_adi, urunler, siparis_tarihi=None, hizli_teslimat_ucreti=0.0, kargo_ucreti=0.0):
        super().__init__(siparis_no, musteri_adi, urunler, siparis_tarihi, kargo_ucreti)
        self.hizli_teslimat_ucreti = hizli_teslimat_ucreti
    # Hızlı teslimat ücretini döndürür
    @property
    def hizli_teslimat_ucreti(self):
        return self._hizli_teslimat_ucreti
    # Hızlı teslimat ücretinin negatif olmamasını sağlar
    @hizli_teslimat_ucreti.setter
    def hizli_teslimat_ucreti(self, deger):
        self._hizli_teslimat_ucreti = self.tutar_dogrula(deger, "Hızlı teslimat ücreti")
    # Hızlı teslimat ücretini ek tutar olarak verir
    def ek_tutar_hesapla(self):
        return self._hizli_teslimat_ucreti
    # Hızlı teslimatın açıklamasını verir
    def teslimat_aciklamasi_getir(self):
        return "hızlı teslimat, ertesi gün kapınızda"
    # Tür adını verir
    def siparis_turu_getir(self):
        return "hizli"
    # Hızlı siparişe özgü alanları verir
    def _ek_alanlar(self):
        return {"hizli_teslimat_ucreti": self._hizli_teslimat_ucreti}
    # Sözlükten hızlı sipariş parametrelerini okur
    @classmethod
    def _ek_alanlari_sozlukten_oku(cls, veri):
        return {"hizli_teslimat_ucreti": veri.get("hizli_teslimat_ucreti", 0.0)}
# Kurumsal indirimli sipariş türü
class KurumsalSiparis(SiparisTaban):
    EN_FAZLA_INDIRIM_ORANI = 0.5
    TESLIMAT_GUNU = 3
    # Kurumsal siparişi şirket adı ve indirim oranıyla oluşturur
    def __init__(self, siparis_no, musteri_adi, urunler, sirket_adi, siparis_tarihi=None, indirim_orani=0.0, kargo_ucreti=0.0):
        super().__init__(siparis_no, musteri_adi, urunler, siparis_tarihi, kargo_ucreti)
        self.sirket_adi = sirket_adi
        self.indirim_orani = indirim_orani
    # Şirket adını döndürür
    @property
    def sirket_adi(self):
        return self._sirket_adi
    # Şirket adının boş olmamasını sağlar
    @sirket_adi.setter
    def sirket_adi(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise ValueError("Şirket adı boş olamaz.")
        self._sirket_adi = deger.strip()
    # İndirim oranını döndürür
    @property
    def indirim_orani(self):
        return self._indirim_orani
    # İndirim oranını 0 ile en yüksek oran arasında tutar
    @indirim_orani.setter
    def indirim_orani(self, deger):
        oran = self.tutar_dogrula(deger, "İndirim oranı")
        if oran > self.EN_FAZLA_INDIRIM_ORANI:
            raise ValueError(f"İndirim oranı en fazla {self.EN_FAZLA_INDIRIM_ORANI} olabilir.")
        self._indirim_orani = oran
    # Uygulanan indirim tutarını hesaplar
    @property
    def indirim_tutari(self):
        return round(self.ara_toplam * self._indirim_orani, 2)
    # İndirimi eksi ek tutar olarak verir
    def ek_tutar_hesapla(self):
        return -self.indirim_tutari
    # Kurumsal teslimatın açıklamasını verir
    def teslimat_aciklamasi_getir(self):
        return f"kurumsal teslimat {self.TESLIMAT_GUNU} gün, %{self._indirim_orani * 100:.0f} indirimli"
    # Tür adını verir
    def siparis_turu_getir(self):
        return "kurumsal"
    # Kurumsal siparişe özgü alanları verir
    def _ek_alanlar(self):
        return {"sirket_adi": self._sirket_adi, "indirim_orani": self._indirim_orani}
    # Sözlükten kurumsal sipariş parametrelerini okur
    @classmethod
    def _ek_alanlari_sozlukten_oku(cls, veri):
        return {"sirket_adi": veri["sirket_adi"], "indirim_orani": veri.get("indirim_orani", 0.0)}
# Stok bilgisini bellekteki bir sözlükte tutan stok arayüzü
class BellekStokArayuzu(StokArayuzuTaban):
    # Başlangıç stoklarını dışarıdan alır
    def __init__(self, stok):
        if not isinstance(stok, dict):
            raise ValueError("Stok verisi sözlük olmalıdır.")
        self._stok = {}
        for stok_kodu, adet in stok.items():
            self._adet_yaz(stok_kodu, adet)
    # stok kodu için stok miktarını doğrulayıp yazar
    def _adet_yaz(self, stok_kodu, adet):
        if isinstance(adet, bool) or not isinstance(adet, int) or adet < 0:
            raise ValueError(f"{stok_kodu} için stok miktarı geçersiz.")
        self._stok[stok_kodu] = adet
    # stok kodu için mevcut stok miktarını verir
    def adet_getir(self, stok_kodu):
        return self._stok.get(stok_kodu, 0)
    # Hareket miktarının pozitif tam sayı olduğunu denetler
    @staticmethod
    def _miktar_dogrula(adet):
        if isinstance(adet, bool) or not isinstance(adet, int) or adet <= 0:
            raise ValueError("Miktar pozitif tam sayı olmalıdır.")
    # Yeterli stok olup olmadığını söyler
    def stok_var_mi(self, stok_kodu, adet):
         self._miktar_dogrula(adet)
        return self._stok.get(stok_kodu, 0) >= adet
    # Stoktan düşer, yetmezse hata verir
    def stok_azalt(self, stok_kodu, adet):
        self._miktar_dogrula(adet)
        if not self.stok_var_mi(stok_kodu, adet):
            raise ValueError(f"{stok_kodu} için yeterli stok yok.")
        self._stok[stok_kodu] -= adet
    # Stoğa geri ekler
    def stok_artir(self, stok_kodu, adet):
        self._miktar_dogrula(adet)
        self._stok[stok_kodu] = self._stok.get(stok_kodu, 0) + adet
# Depo servisinin ilgili fonksiyonlarını dışarıdan alır
class FonksiyonStokArayuzu(StokArayuzuTaban):
    # Depo fonksiyonlarını dışarıdan alır
    def __init__(self, stok_kontrol_fonksiyonu, azaltma_fonksiyonu, artirma_fonksiyonu):
        for fonksiyon in (stok_kontrol_fonksiyonu, azaltma_fonksiyonu, artirma_fonksiyonu):
            if not callable(fonksiyon):
                raise TypeError("Stok fonksiyonları çağrılabilir olmalıdır.")
        self._stok_kontrol_fonksiyonu = stok_kontrol_fonksiyonu
        self._azaltma_fonksiyonu = azaltma_fonksiyonu
        self._artirma_fonksiyonu = artirma_fonksiyonu
    # Depo fonksiyonuyla stok kontrolü yapar
    def stok_var_mi(self, stok_kodu, adet):
        return bool(self._stok_kontrol_fonksiyonu(stok_kodu, adet))
    # Depo fonksiyonuyla stok düşer
    def stok_azalt(self, stok_kodu, adet):
        self._azaltma_fonksiyonu(stok_kodu, adet)
    # Depo fonksiyonuyla stok artırır
    def stok_artir(self, stok_kodu, adet):
        self._artirma_fonksiyonu(stok_kodu, adet)
 # Sipariş iş kurallarını yürüten servis sınıfı
class SiparisServisi:
    SIPARIS_TURLERI = {"standart": StandartSiparis, "hizli": HizliSiparis, "kurumsal": KurumsalSiparis}
    # Servisi veri deposu ve isteğe bağlı stok arayüzüyle kurar
    def __init__(self, veri_deposu, stok_arayuzu=None, baslangic_no=1):
        if stok_arayuzu is not None and not isinstance(stok_arayuzu, StokArayuzuTaban):
            raise TypeError("Stok arayüzü StokArayuzuTaban olmalıdır.")
        if not all(hasattr(veri_deposu, ad) for ad in ("ekle", "guncelle", "no_ile_bul", "var_mi")):
            raise TypeError("Veri deposu gerekli metotlara sahip olmalıdır.")
        self._veri_deposu = veri_deposu
        self._stok_arayuzu = stok_arayuzu
        self._sonraki_no = baslangic_no
    # Tür adından sipariş sınıfını bulur
    @classmethod
    def siparis_sinifi_bul(cls, siparis_turu):
        siparis_sinifi = cls.SIPARIS_TURLERI.get(str(siparis_turu).lower())
        if siparis_sinifi is None:
            raise ValueError(f"Bilinmeyen sipariş türü: {siparis_turu}")
        return siparis_sinifi
    # Kayıtlı sözlükten doğru türde sipariş üretir
    @classmethod
    def sozlukten_siparis_uret(cls, veri):
        if not isinstance(veri, dict) or "siparis_turu" not in veri:
            raise ValueError("Sipariş verisinde siparis_turu alanı yok.")
        return cls.siparis_sinifi_bul(veri["siparis_turu"]).sozlukten_olustur(veri)
    # Ham ürün verilerini SiparisKalemi listesine çevirir
    @staticmethod
    def urunleri_olustur(urun_verileri):
        if not isinstance(urun_verileri, (list, tuple)):
            raise ValueError("Ürünler liste olarak verilmelidir.")
        urunler = []
        for satir in urun_verileri:
            if isinstance(satir, SiparisKalemi):
                urunler.append(satir)
            elif isinstance(satir, dict):
                 urunler.append(SiparisKalemi.sozlukten_olustur(satir))
            else:
                raise ValueError("Ürün satırı sözlük veya SiparisKalemi olmalıdır.")
        return urunler
    # Günlük rapor sözlüğünü okunabilir metne çevirir
    @staticmethod
    def gunluk_raporu_bicimle(rapor):
        metin_satirlari = [
            f"=== Günlük Sipariş Raporu ({rapor['date']}) ===",f"Toplam sipariş : {rapor['order_count']}",f"İptal edilen   : {rapor['cancelled_count']}",
            f"Ciro: {rapor['total_revenue']:.2f} TL", f"Ortalama tutar : {rapor['average_order_amount']:.2f} TL",]
        for durum, say in rapor["status_counts"].items():
            metin_satirlari.append(f"  durum {durum}: {say}")
        for siparis_turu, say in rapor["type_counts"].items():
            metin_satirlari.append(f"  tür {siparis_turu}: {say}")
        return "\n".join(metin_satirlari)
    # Çakışmayan yeni bir sipariş ID'si üretir
    def _benzersiz_no_uret(self):
        siparis_no = self.no_uret(self._sonraki_no)
        while self._veri_deposu.var_mi(siparis_no):
            self._sonraki_no += 1
            siparis_no = self.no_uret(self._sonraki_no)
        self._sonraki_no += 1
        return siparis_no
    # Sayıdan sipariş ID'si üretir
    def no_uret(self, numara):
        return SiparisTaban.siparis_no_uret(numara)
    # Siparişin hedef duruma geçebildiğini denetler
    def _gecisi_denetle(self, siparis, hedef_durum):
        if not SiparisTaban.gecis_gecerli_mi(siparis.durum, hedef_durum):
            raise ValueError(f"{siparis.siparis_no}: {siparis.durum} durumundan {hedef_durum} durumuna geçilemez.")
    # Tüm kalemler için stok var mı bakıp stoğu düşürür
    def _stok_ayir(self, siparis):
        eksik = [kalem.stok_kodu for kalem in siparis.urunler if not self._stok_arayuzu.stok_var_mi(kalem.stok_kodu, kalem.adet)]
        if eksik:
            raise ValueError(f"Yetersiz stok: {', '.join(eksik)}")
        ayrilan = []
        try:
            for kalem in siparis.urunler:
                self._stok_arayuzu.stok_azalt(kalem.stok_kodu, kalem.adet)
                ayrilan.append(kalem)
        except Exception:
            self._stok_iade_et(ayrilan)
            raise
    # Verilen kalemleri depoya geri ekler
    def _stok_iade_et(self, urunler):
        for kalem in urunler:
            self._stok_arayuzu.stok_artir(kalem.stok_kodu, kalem.adet)
    # Yeni sipariş oluşturup veri deposu'ye ekler
    def siparis_olustur(self, siparis_turu, musteri_adi, urun_verileri, siparis_no=None, siparis_tarihi=None, **secenekler):
        siparis_sinifi = self.siparis_sinifi_bul(siparis_turu)
        urunler = self.urunleri_olustur(urun_verileri)
        if siparis_no is None:
            siparis_no = self._benzersiz_no_uret()
        try:
            siparis = siparis_sinifi(siparis_no=siparis_no,musteri_adi=musteri_adi,urunler=urunler,siparis_tarihi=siparis_tarihi,**secenekler,)
        except TypeError as hata:
            raise ValueError(f"Geçersiz sipariş seçenekleri: {hata}") from hata
        self._veri_deposu.ekle(siparis)
        return siparis
    # ID ile siparişi getirir, yoksa hata verir
    def siparis_getir(self, siparis_no):
        siparis = self._veri_deposu.no_ile_bul(str(siparis_no).strip())
        if siparis is None:
            raise KeyError(f"Sipariş bulunamadı: {siparis_no}")
        return siparis
    # Stoğu kontrol edip düşürerek siparişi onaylar
    def siparisi_onayla(self, siparis_no):
        # Stoğu kontrol edip düşürerek siparişi onaylar
    def siparisi_onayla(self, siparis_no):
        siparis = self.siparis_getir(siparis_no)
        self._gecisi_denetle(siparis, "approved")
        onceki_durum, onceki_gecmis = siparis.durum, siparis.gecmis
        if self._stok_arayuzu is not None:
            self._stok_ayir(siparis)
        siparis.onayla()
        try:
            self._veri_deposu.guncelle(siparis)
        except Exception:
            siparis._durum, siparis._gecmis = onceki_durum, onceki_gecmis
            if self._stok_arayuzu is not None:
                self._stok_iade_et(siparis.urunler)
            raise
        return siparis
    # approved siparişi paketlenmiş yapar
    def siparisi_paketle(self, siparis_no):
        siparis = self.siparis_getir(siparis_no)
        siparis.paketle()
        self._veri_deposu.guncelle(siparis)
        return siparis
    # Siparişi iptal eder, ayrılmış stoğu depoya iade eder
    def siparisi_iptal_et(self, siparis_no):
        siparis = self.siparis_getir(siparis_no)
        self._gecisi_denetle(siparis, "cancelled")
        if self._stok_arayuzu is not None and siparis.durum in ("approved", "packed"):
            self._stok_iade_et(siparis.urunler)
        siparis.iptal_et()
        self._veri_deposu.guncelle(siparis)
        return siparis
    # Siparişin türüne göre toplam tutarını hesaplar
    def siparis_toplami_hesapla(self, siparis_no):
        return self.siparis_getir(siparis_no).toplam_hesapla()
    # İptal edilmeyen siparişlerin toplamını türe göre gruplar
    def ture_gore_toplamlar_hesapla(self):
        toplamlar = {}
        for siparis in self._veri_deposu.tumunu_getir():
            if siparis.aktif_mi():
                anahtar = siparis.siparis_turu_getir()
                toplamlar[anahtar] = round(toplamlar.get(anahtar, 0.0) + siparis.toplam_hesapla(), 2)
        return toplamlar
    # Müşterinin tüm siparişlerini listeler
    def musteriye_gore_listele(self, musteri_adi):
        return self._veri_deposu.musteriye_gore_bul(musteri_adi)
    # Belirli durumdaki siparişleri listeler
    def duruma_gore_listele(self, durum):
        if durum not in SiparisTaban.gecerli_durumlari_getir():
            raise ValueError(f"Geçersiz durum: {durum}")
        return self._veri_deposu.duruma_gore_bul(durum)
    # Kargo modülünün kullanacağı paketlenmiş siparişleri listeler
    def paketlenmis_siparisleri_listele(self):
        return self._veri_deposu.duruma_gore_bul("packed")
    # Siparişin paketlenmiş olup olmadığını söyler
    def siparis_paketlendi_mi(self, siparis_no):
        return self.siparis_getir(siparis_no).durum == "packed"
    # Her durum için sipariş sayısını verir
    def duruma_gore_say(self):
        sayilar = {durum: 0 for durum in SiparisTaban.gecerli_durumlari_getir()}
        for siparis in self._veri_deposu.tumunu_getir():
            sayilar[siparis.durum] += 1
        return sayilar
    # Belirli bir günün sipariş raporunu üretir
    def gunluk_rapor_uret(self, rapor_tarihi=None):
        gun = SiparisTaban.tarih_coz(rapor_tarihi) if rapor_tarihi is not None else date.today()
        siparisler = [siparis for siparis in self._veri_deposu.tumunu_getir() if siparis.siparis_tarihi == gun]
        aktif = [siparis for siparis in siparisler if siparis.aktif_mi()]
        ciro = round(sum(siparis.toplam_hesapla() for siparis in aktif), 2)
        durum_sayilari = {durum: 0 for durum in SiparisTaban.gecerli_durumlari_getir()}
        tur_sayilari = {}
        for siparis in siparisler:
            durum_sayilari[siparis.durum] += 1
            tur_sayilari[siparis.siparis_turu_getir()] = tur_sayilari.get(siparis.siparis_turu_getir(), 0) + 1
        ortalama = round(ciro / len(aktif), 2) if aktif else 0.0
        return {"date": gun.isoformat(),"order_count": len(siparisler),"cancelled_count": durum_sayilari["cancelled"],
                "total_revenue": ciro,"average_order_amount": ortalama,
            "status_counts": durum_sayilari,"type_counts": tur_sayilari,}
