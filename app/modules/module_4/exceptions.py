# İade Yönetimi modülündeki hatalar için oluşturulan sınıf.
class IadeHatasi(Exception):

    # Hata mesajı ve hata kodunu başlatır.
    def __init__(self, mesaj, hata_kodu="IADE_HATASI"):
        super().__init__(mesaj)
        self.mesaj = mesaj
        self.hata_kodu = hata_kodu

    # Hatayı kod ve mesajıyla birlikte okunabilir metne çevirir.
    def __str__(self):
        return f"[{self.hata_kodu}] {self.mesaj}"


# Geçersiz tutar, gün, sebep veya parametre girişlerinde fırlatılır.
class GecersizIadeVerisiHatasi(IadeHatasi):

    # Hatalı alan adını ve açıklamayı başlatır.
    def __init__(self, mesaj, alan=None):
        self.alan = alan
        super().__init__(mesaj, hata_kodu="GECERSIZ_VERI")


# Depoda aranan iade kaydı bulunamadığında fırlatılır.
class IadeBulunamadiHatasi(IadeHatasi):

    # Bulunamayan iade kimliğini saklayarak hatayı başlatır.
    def __init__(self, iade_id):
        self.iade_id = iade_id
        mesaj = f"'{iade_id}' ID'ye sahip iade talebi bulunamadı."
        super().__init__(mesaj, hata_kodu="IADE_BULUNAMADI")


# Aynı ID veya aktif talebi olan sipariş için yeni talep açıldığında fırlatılır.
class MukerrerIadeHatasi(IadeHatasi):

    # Çakışan kayıt kimliğini saklayarak hatayı başlatır.
    def __init__(self, referans_id, mesaj=None):
        self.referans_id = referans_id
        hata_mesaji = mesaj or f"'{referans_id}' için zaten aktif bir iade kaydı bulunuyor."
        super().__init__(hata_mesaji, hata_kodu="TEKRARLANMIS_IADE")


# Yasal iade süresi aşıldığında fırlatılır.
class IadeSuresiAsimiHatasi(IadeHatasi):

    # Geçen gün ve izin verilen azami gün bilgisiyle hatayı başlatır.
    def __init__(self, gecen_gun, maksimum_gun=14):
        self.gecen_gun = gecen_gun
        self.maksimum_gun = maksimum_gun
        mesaj = f"Teslimattan bu yana {gecen_gun} gün geçti; azami iade süresi {maksimum_gun} gündür."
        super().__init__(mesaj, hata_kodu="SURE_ASIMI")


# İzin verilmeyen bir iade durumu geçişi denendiğinde fırlatılır.
class GecersizDurumGecisiHatasi(IadeHatasi):

    # Mevcut ve hedeflenen durum bilgisiyle hatayı başlatır.
    def __init__(self, mevcut_durum, hedef_durum):
        self.mevcut_durum = mevcut_durum
        self.hedef_durum = hedef_durum
        mesaj = f"'{mevcut_durum}' durumundan '{hedef_durum}' durumuna geçiş yapılamaz."
        super().__init__(mesaj, hata_kodu="GECERSIZ_DURUM_GECISI")


# İade talebi onayı için gereken uygunluk koşullarını sağlamadığında fırlatılır.
class IadeUygunlukHatasi(IadeHatasi):

    # Uygunsuzluk gerekçesiyle hatayı başlatır.
    def __init__(self, mesaj="İade talebi onay için uygunluk koşullarını sağlamıyor."):
        super().__init__(mesaj, hata_kodu="UYGUNLUK_HATASI")