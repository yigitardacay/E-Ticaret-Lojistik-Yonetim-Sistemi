class TasimaLimitleri:
    MAKS_AGIRLIK_KG = 30.0
    MAKS_DESI = 40.0
    MAKS_UZUNLUK_CM = 120.0
    MAX_BEYAN_DEGERI_TL = 10000.0
    AZAMI_HASAR_TAZMINAT_TL = 2500.0
    AZAMI_KAYIP_TAZMINAT_TL = 5000.0
    Gecerli_Durumlar = (
        "HAZIRLANIYOR",
        "SUBEDE_KABUL",
        "AKTARMADA",
        "DAGITIMDA",
        "TESLIM_EDILDI",
        "IADE",
        "HASARLI",
    )
    Yasakli_Urunler = (
        "yanici_madde",
        "patlayici",
        "canli_hayvan",
        "nakit_para",
        "bozulabilir_gida",
        "akaryakit",
    )
    FERAGAT_GEREKTIRENLER = (
        "ambalajsiz_cam",
        "ev_yapimi_gida",
        "ambalajsiz_elektronik",
    )