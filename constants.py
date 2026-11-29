class TasimaLimitleri:
    MAKS_AGIRLIK_KG = 30
    MAKS_DESI = 40
    MAKS_UZUNLUK_CM = 120
    MAKS_KOLI_DEGERI_TL = 10000
    AZAMI_HASAR_TAZMINAT_TL = 2500
    AZAMI_KAYIP_TAZMINAT_TL = 5000
    Gecerli_Durumlar=("HAZIRLANIYOR","SUBEDE_KABUL","AKTARMADA", "DAGITIMDA","TESLIM_EDILDI","IADE", "HASARLI")
    Yasakli_İcerikler = ("yanici_madde","patlayici","silah","canli_hayvan","nakit_para")
    Feragat_Gerektirenler=("ambalahjsiz_Cam""ev_yapimi_gida","ambalajsiz_elektronik")
    def __setattr__(self,anahtar,deger):
        raise AttributeError("Sabit limitler sonradan değiştirilemez!")
    