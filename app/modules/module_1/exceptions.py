# Depo yönetimi modülündeki tüm iş kuralı hataları için taban istisna sınıfı
class DepoHatasi(ValueError):
    pass


# Raf veya bölüm kapasitesi aşıldığında fırlatılan istisna sınıfı
class KapasiteAsimiHatasi(DepoHatasi):
    pass


# Ürün türü ile hedef depo bölümü uyuşmadığında fırlatılan istisna sınıfı
class BolumUyumsuzluguHatasi(DepoHatasi):
    pass


# Ürün bulunamadığında veya stok yetersiz kaldığında fırlatılan istisna sınıfı
class YetersizStokHatasi(DepoHatasi):
    pass


# Geçersiz tip, boş metin veya sınır dışı değer girildiğinde fırlatılan istisna sınıfı
class GecersizVeriHatasi(DepoHatasi):
    pass