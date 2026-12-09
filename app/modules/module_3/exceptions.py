class KargoHatasi(ValueError):
    def __init__(self, mesaj, takip_no="Belirsiz"):
        if not isinstance(mesaj, str):
            raise TypeError("Mesaj string olmalidir")
        if not isinstance(takip_no, str):
            raise TypeError("takip_no string olmalidir")
        self.mesaj = mesaj
        self.takip_no = takip_no
        super().__init__(f"[{takip_no}] {mesaj}")


class FizikselLimitHatasi(KargoHatasi):
    pass


class MaliLimitHatasi(KargoHatasi):
    pass


class BelgeVeKimlikHatasi(KargoHatasi):
    pass


class YasakliUrunHatasi(KargoHatasi):
    pass


class DurumGecisHatasi(KargoHatasi):
    pass


class KayitBulunamadiHatasi(KargoHatasi):
    pass


KargoMevzuatHatasi = KargoHatasi
YasakliGonderiHatasi = YasakliUrunHatasi
LimitAsimiHatasi = FizikselLimitHatasi
EksikBelgeHatasi = BelgeVeKimlikHatasi
YetersizAmbalajHatasi = KargoHatasi
KargoBulunamadiHatasi = KayitBulunamadiHatasi
GecersizDurumGecisiHatasi = DurumGecisHatasi
TeslimatOtpHatasi = BelgeVeKimlikHatasi
