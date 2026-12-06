from .exceptions import KargoHatasi
from .implementations import (AyniGunKuryeKargo,EkspresKargo,KapidaOdemeliKargo,KirilganKargo,SogukZincirKargo,StandartKargo,)
from .repository import KargoRepository
from .service import KargoServisi

def demo_calistir():
    print("=== KARGO MODÜLÜ ÇALIŞTIRMA DEMOSU ===")
    repo = KargoRepository()
    servis = KargoServisi(repo)
    k1 = StandartKargo(
        "TRK101", "SIP01", "BIREYSEL", "10000000146",
        "Ahmet Yılmaz", "Ankara", 4.0, 20, 20, 20, 800.0, "kitap", subeden_teslim=True)
   