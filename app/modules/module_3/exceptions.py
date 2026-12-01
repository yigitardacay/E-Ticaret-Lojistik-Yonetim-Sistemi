class KargoMevzuatHatasi(Exception):
    """Kargo kabul ve taşıma mevzuatı temel istisna sınıfı."""
    pass


class YasakliGonderiHatasi(KargoMevzuatHatasi):
    """Madde 3 kapsamında taşınması kesinlikle yasak olan ürünlerde fırlatılır."""
    pass


class LimitAsimiHatasi(KargoMevzuatHatasi):
    """30 kg, 40 desi, 1.20 metre uzunluk veya 10.000 TL ürün değeri aşıldığında fırlatılır."""
    pass


class EksikBelgeHatasi(KargoMevzuatHatasi):
    """TCKN, Vergi No, Sevk İrsaliyesi veya Sorumluluk Belgesi eksik olduğunda fırlatılır."""
    pass


class YetersizAmbalajHatasi(KargoMevzuatHatasi):
    """Ambalaj standartlara uygun değilse ve iyileştirme yapılmadıysa fırlatılır."""
    pass


class KargoBulunamadiHatasi(KargoMevzuatHatasi):
    """Takip numarasına ait gönderi bulunamadığında fırlatılır."""
    pass


class GecersizDurumGecisiHatasi(KargoMevzuatHatasi):
    """Durum akışına aykırı işlem yapıldığında fırlatılır."""
    pass


class TeslimatOtpHatasi(KargoMevzuatHatasi):
    """Alıcı teslimat doğrulama kodu (OTP) uyuşmadığında fırlatılır."""
    pass