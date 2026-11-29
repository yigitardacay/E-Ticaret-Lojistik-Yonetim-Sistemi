class KargoHatasi(Exception):
    """Kargo modülündeki tüm özel istisnaların temel sınıfı."""
    def __init__(self,mesaj,takip_no="Belirsiz"):
        if not isinstance(mesaj,str):
            raise TypeError("Mesaj string olmalidir")
        self.mesaj=mesaj
        if not isinstance(takip_no,str):
          raise TypeError("takip_no string olmalidir")
        super().__init__(f"[{takip_no}] {mesaj}")
class FizikselLimitAsimiHatasi(KargoHatasi):
    """Ağırlık (30 kg), desi (40) veya uzunluk (120 cm) sınırı aşıldığında fırlatılır."""


class MaliLimitAsimiHatasi(KargoHatasi):
    """Beyan edilen koli değeri 10.000 TL sınırını aştığında fırlatılır."""


class KimlikVeBelgeHatasi(KargoHatasi):
    """TCKN, VKN veya ticari irsaliye doğrulaması başarısız olduğunda fırlatılır."""


class YasakliIcerikHatasi(KargoHatasi):
    """Taşınması yasaklı ürün tespit edildiğinde fırlatılır."""


class DurumGecisHatasi(KargoHatasi):
    """Geçersiz kargo durum geçişi (ör. teslim edilmiş kargoyu iptal etme) yapıldığında fırlatılır."""


class KayitBulunamadiHatasi(KargoHatasi):
    """Repository üzerinde aranan takip numarasına ait kayıt bulunamadığında fırlatılır."""