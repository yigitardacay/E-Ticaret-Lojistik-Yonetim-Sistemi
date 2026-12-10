# Temel gönderi soyut sınıfını, taşıma sabitlerini ve özel istisna sınıfını içe aktarıyoruz
from .base import Gonderi
from .constants import TasimaLimitleri
from .exceptions import KargoHatasi


# ==============================================================================
# 1. STANDART KARGO ALT SINIFI
# ==============================================================================
class StandartKargo(Gonderi):
    # Standart gönderiler için belirlenen sabit taban ücret ve birim ağırlık/desi fiyatı
    TABAN_UCRET = 45.0
    BIRIM_FIYAT = 8.5

    def __init__(
        self,
        takip_no,
        siparis_no,
        gonderici_tipi,
        kimlik_no,
        alici_ad,
        varis_ili,
        agirlik_kg,
        en_cm,
        boy_cm,
        yukseklik_cm,
        beyan_degeri_tl,
        icerik_kategorisi,
        irsaliye_no=None,
        subeden_teslim=False,
    ):
        # Şubeden teslim seçeneği işaretlendiyse indirim uygulamak üzere saklıyoruz
        self.subeden_teslim = subeden_teslim

        # Ortak gönderi niteliklerini ve doğrulamalarını üst sınıf (Gonderi) üzerinden başlatıyoruz
        super().__init__(
            takip_no,
            siparis_no,
            gonderici_tipi,
            kimlik_no,
            alici_ad,
            varis_ili,
            agirlik_kg,
            en_cm,
            boy_cm,
            yukseklik_cm,
            beyan_degeri_tl,
            icerik_kategorisi,
            irsaliye_no,
        )

    # Standart kargo taşıma ücretini hesaplar; şubeden teslim seçildiyse %15 indirim uygular
    def ucret_hesapla(self):
        tutar = self.TABAN_UCRET + (self.ucretlendirme_birimi * self.BIRIM_FIYAT)
        if self.subeden_teslim:
            tutar = tutar * 0.85
        return round(tutar, 2)

    # Feragatname gerektiren ürün kategorilerinde gönderici onayının alınıp alınmadığını denetler
    def kabul_sartlarini_denetle(self):
        if (
            self.icerik_kategorisi in TasimaLimitleri.FERAGAT_GEREKTIRENLER
            and not self._feragat_onayli
        ):
            raise KargoHatasi(
                "Bu içerik için sorumluluk feragatnamesi onayı şarttır.", self.takip_no
            )
        return True

    # Standart kara yolu teslimatı için tahmini teslim süresini saat cinsinden döndürür
    def teslimat_suresi_saat(self):
        return 72


# ==============================================================================
# 2. KAPIDA ÖDEMELİ KARGO ALT SINIFI
# ==============================================================================
class KapidaOdemeliKargo(Gonderi):
    # Kapıda tahsilatlı gönderiler için sabit taban ücret ve birim fiyatı
    TABAN_UCRET = 60.0
    BIRIM_FIYAT = 9.0

    def __init__(
        self,
        takip_no,
        siparis_no,
        gonderici_tipi,
        kimlik_no,
        alici_ad,
        varis_ili,
        agirlik_kg,
        en_cm,
        boy_cm,
        yukseklik_cm,
        beyan_degeri_tl,
        icerik_kategorisi,
        tahsilat_tutari,
        irsaliye_no=None,
    ):
        # Teslimat anında alıcıdan tahsil edilecek ürün bedelini kaydediyoruz
        self.tahsilat_tutari = tahsilat_tutari

        # Ortak gönderi niteliklerini üst sınıfa iletiyoruz
        super().__init__(
            takip_no,
            siparis_no,
            gonderici_tipi,
            kimlik_no,
            alici_ad,
            varis_ili,
            agirlik_kg,
            en_cm,
            boy_cm,
            yukseklik_cm,
            beyan_degeri_tl,
            icerik_kategorisi,
            irsaliye_no,
        )

    # Standart hesaplamaya ek olarak 25.0 TL kapıda tahsilat hizmet bedeli ekler
    def ucret_hesapla(self):
        tutar = self.TABAN_UCRET + (self.ucretlendirme_birimi * self.BIRIM_FIYAT) + 25.0
        return round(tutar, 2)

    # Tahsilat tutarının belirlenen 5000 TL üst sınırını aşıp aşmadığını kontrol eder
    def kabul_sartlarini_denetle(self):
        if self.tahsilat_tutari > 5000.0:
            raise KargoHatasi(
                "Kapıda ödeme tahsilat tutarı 5000 TL'yi geçemez.", self.takip_no
            )
        return True

    # Kapıda ödemeli gönderinin tahmini teslimat süresini saat cinsinden döndürür
    def teslimat_suresi_saat(self):
        return 72


# ==============================================================================
# 3. EKSPRES KARGO ALT SINIFI
# ==============================================================================
class EkspresKargo(Gonderi):
    # Hızlı ve öncelikli teslimatlar için belirlenen yüksek taban ve birim tarifesi
    TABAN_UCRET = 110.0
    BIRIM_FIYAT = 16.0

    def __init__(
        self,
        takip_no,
        siparis_no,
        gonderici_tipi,
        kimlik_no,
        alici_ad,
        varis_ili,
        agirlik_kg,
        en_cm,
        boy_cm,
        yukseklik_cm,
        beyan_degeri_tl,
        icerik_kategorisi,
        irsaliye_no=None,
        hiz_katsayisi=1.25,
    ):
        # Ekspres gönderi öncelik çarpanını (varsayılan 1.25) tanımlıyoruz
        self.hiz_katsayisi = hiz_katsayisi

        # Temel gönderi özelliklerini üst sınıf yapıcısı ile doğrulayarak oluşturuyoruz
        super().__init__(
            takip_no,
            siparis_no,
            gonderici_tipi,
            kimlik_no,
            alici_ad,
            varis_ili,
            agirlik_kg,
            en_cm,
            boy_cm,
            yukseklik_cm,
            beyan_degeri_tl,
            icerik_kategorisi,
            irsaliye_no,
        )

    # Hesaplanan temel taşıma tutarını hız katsayısı ile çarparak nihai ücreti bulur
    def ucret_hesapla(self):
        tutar = (
            self.TABAN_UCRET + (self.ucretlendirme_birimi * self.BIRIM_FIYAT)
        ) * self.hiz_katsayisi
        return round(tutar, 2)

    # Hava yolu taşıma güvenliği gereği batarya kategorisindeki ürünleri reddeder
    def kabul_sartlarini_denetle(self):
        if self.icerik_kategorisi == "batarya":
            raise KargoHatasi(
                "Ekspres hava kargoda batarya taşınamaz.", self.takip_no
            )
        return True

    # Ekspres teslimat için 24 saatlik taahhüt süresini döndürür
    def teslimat_suresi_saat(self):
        return 24


# ==============================================================================
# 4. SOĞUK ZİNCİR KARGO ALT SINIFI
# ==============================================================================
class SogukZincirKargo(Gonderi):
    # Isı kontrollü araç ve özel muhafaza gerektiren gönderilerin taban ve birim ücreti
    TABAN_UCRET = 140.0
    BIRIM_FIYAT = 14.0

    def __init__(
        self,
        takip_no,
        siparis_no,
        gonderici_tipi,
        kimlik_no,
        alici_ad,
        varis_ili,
        agirlik_kg,
        en_cm,
        boy_cm,
        yukseklik_cm,
        beyan_degeri_tl,
        icerik_kategorisi,
        sicaklik_c,
        termal_kutu_var,
        irsaliye_no=None,
    ):
        # Taşıma sırasında korunması gereken hedef sıcaklığı ve termal kutu durumunu tutuyoruz
        self.sicaklik_c = sicaklik_c
        self.termal_kutu_var = termal_kutu_var

        # Ortak gönderi alanlarını üst sınıfa aktarıyoruz
        super().__init__(
            takip_no,
            siparis_no,
            gonderici_tipi,
            kimlik_no,
            alici_ad,
            varis_ili,
            agirlik_kg,
            en_cm,
            boy_cm,
            yukseklik_cm,
            beyan_degeri_tl,
            icerik_kategorisi,
            irsaliye_no,
        )

    # Donmuş ürünlerde (<= 0°C) 65 TL, serin muhafazada (> 0°C) 35 TL soğutma farkı ekler
    def ucret_hesapla(self):
        sogutma_farki = 65.0 if self.sicaklik_c <= 0 else 35.0
        tutar = (
            self.TABAN_UCRET
            + (self.ucretlendirme_birimi * self.BIRIM_FIYAT)
            + sogutma_farki
        )
        return round(tutar, 2)

    # Soğuk zincir bozulmaması için gönderinin termal kutu içinde olmasını zorunlu kılar
    def kabul_sartlarini_denetle(self):
        if not self.termal_kutu_var:
            raise KargoHatasi(
                "Soğuk zincir kargoda termal kutu zorunludur.", self.takip_no
            )
        return True

    # Soğuk zincir gönderilerinin tahmini teslimat süresini (36 saat) döndürür
    def teslimat_suresi_saat(self):
        return 36


# ==============================================================================
# 5. KIRILGAN KARGO ALT SINIFI
# ==============================================================================
class KirilganKargo(Gonderi):
    # Hassas ve darbe almaması gereken gönderiler için taban ve birim tarifesi
    TABAN_UCRET = 95.0
    BIRIM_FIYAT = 12.0

    def __init__(
        self,
        takip_no,
        siparis_no,
        gonderici_tipi,
        kimlik_no,
        alici_ad,
        varis_ili,
        agirlik_kg,
        en_cm,
        boy_cm,
        yukseklik_cm,
        beyan_degeri_tl,
        icerik_kategorisi,
        ozel_ambalaj_var,
        irsaliye_no=None,
    ):
        # Koruyucu baloncuklu/köpüklü özel ambalaj bulunup bulunmadığını kaydediyoruz
        self.ozel_ambalaj_var = ozel_ambalaj_var

        # Ortak gönderi niteliklerini üst sınıfa devrediyoruz
        super().__init__(
            takip_no,
            siparis_no,
            gonderici_tipi,
            kimlik_no,
            alici_ad,
            varis_ili,
            agirlik_kg,
            en_cm,
            boy_cm,
            yukseklik_cm,
            beyan_degeri_tl,
            icerik_kategorisi,
            irsaliye_no,
        )

    # Temel taşıma ücretine ek olarak ürün beyan değerinin %2'si kadar sigorta primi ekler
    def ucret_hesapla(self):
        sigorta = self.beyan_degeri_tl * 0.02
        tutar = self.TABAN_UCRET + (self.ucretlendirme_birimi * self.BIRIM_FIYAT) + sigorta
        return round(tutar, 2)

    # Kırılgan ürünlerin darbe emici özel ambalajı yoksa şubeden kabulünü engeller
    def kabul_sartlarini_denetle(self):
        if not self.ozel_ambalaj_var:
            raise KargoHatasi(
                "Kırılgan kargoda koruyucu özel ambalaj zorunludur.", self.takip_no
            )
        return True

    # Kırılgan kargoların özenli elleçleme dahil tahmini teslimat süresini döndürür
    def teslimat_suresi_saat(self):
        return 48
