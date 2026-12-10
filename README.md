# E-Ticaret Lojistik Yönetim Sistemi

Nesne Yönelimli Programlama dersi kapsamında geliştirilen bu Python projesi; bir e-ticaret işletmesinin depo, sipariş, kargo ve iade süreçlerini modüler biçimde yönetir. Proje; soyut sınıflar, kalıtım, kapsülleme, çok biçimlilik, servis ve repository katmanları ile modüller arası etkileşim örnekleri içerir.

## Ekip ve katkılar

**Ekip adı:** CLAY

**Proje konusu:** E-ticaret depo, sipariş, kargo ve iade süreçlerinin yönetimi

| Üye | GitHub | Sorumlu modül |
|---|---|---|
| Onur Yurdakul | [@GumballForLXRD](https://github.com/GumballForLXRD) | Modül 1 — Depo yönetimi |
| Kahraman Gökçe | [@kahramangokce2007-lab](https://github.com/kahramangokce2007-lab) | Modül 2 — Sipariş yönetimi |
| Berktuğ Öztürk | [@OZTRK61](https://github.com/OZTRK61) | Modül 3 — Kargo yönetimi |
| Yiğit Arda Çay | [@yigitardacay](https://github.com/yigitardacay) | Modül 4 — İade yönetimi |

### Modül sorumlulukları, dosyalar ve sınıflar

- **Modül 1 — Onur Yurdakul**
  - Dosyalar: `app/modules/module_1/base.py`, `implementations.py`, `repository.py`, `exceptions.py`, `demo.py`, `__init__.py`, `tests/test_module_1.py`
  - Sınıflar: `StockItemBase`, `StandardItem`, `ColdChainItem`, `FragileItem`, `HazardousItem`, `DepoRepository`, `DepoServisi`; `DepoHatasi`, `KapasiteAsimiHatasi`, `BolumUyumsuzluguHatasi`, `YetersizStokHatasi`, `GecersizVeriHatasi`
- **Modül 2 — Kahraman Gökçe**
  - Dosyalar: `app/modules/module_2/base.py`, `implementations.py`, `repository.py`, `demo.py`, `__init__.py`, `tests/test_module_2.py`
  - Sınıflar: `SiparisKalemi`, `StokArayuzuTaban`, `SiparisTaban`, `StandartSiparis`, `HizliSiparis`, `KurumsalSiparis`, `BellekStokArayuzu`, `FonksiyonStokArayuzu`, `SiparisServisi`, `SiparisVeriDeposu`, `JsonSiparisVeriDeposu`
- **Modül 3 — Berktuğ Öztürk**
  - Dosyalar: `app/modules/module_3/base.py`, `implementations.py`, `repository.py`, `service.py`, `constants.py`, `exceptions.py`, `demo.py`, `__init__.py`, `tests/test_module_3.py`
  - Sınıflar: `Gonderi`, `StandartKargo`, `KapidaOdemeliKargo`, `EkspresKargo`, `SogukZincirKargo`, `KirilganKargo`, `KargoRepository`, `KargoServisi`, `TasimaLimitleri`; `KargoHatasi`, `FizikselLimitHatasi`, `MaliLimitHatasi`, `BelgeVeKimlikHatasi`, `YasakliUrunHatasi`, `DurumGecisHatasi`, `KayitBulunamadiHatasi`
- **Modül 4 — Yiğit Arda Çay**
  - Dosyalar: `app/modules/module_4/base.py`, `implementations.py`, `repository.py`, `service.py`, `exceptions.py`, `demo.py`, `__init__.py`, `tests/test_module_4.py`
  - Sınıflar: `TemelIadeTalebi`, `HasarliUrunIadesi`, `YanlisUrunIadesi`, `MusteriTercihiIadesi`, `EksikUrunIadesi`, `GarantiKapsamiIadesi`, `IadeDeposu`, `IadeServisi`; `IadeHatasi`, `GecersizIadeVerisiHatasi`, `IadeBulunamadiHatasi`, `MukerrerIadeHatasi`, `IadeSuresiAsimiHatasi`, `GecersizDurumGecisiHatasi`, `IadeUygunlukHatasi`

`main.py`, dört modül arasındaki uçtan uca entegrasyon senaryosunu çalıştırır.

## Gereksinimler

- Python 3
- Testleri çalıştırmak için `pytest`

Uygulamanın çalışma zamanı için Python standart kütüphanesi dışında bir paket gerekmez. `pytest` yalnızca testleri çalıştırmak içindir.

## Kurulum

Komutları depo kök klasöründe çalıştırın.

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install pytest
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pytest
```

## Çalıştırma

Tüm modüllerin birbiriyle etkileşimini gösteren ana senaryo:

```bash
python main.py
```

Bir modülü diğerlerinden bağımsız çalıştırmak için:

```bash
python -m app.modules.module_1.demo
python -m app.modules.module_2.demo
python -m app.modules.module_3.demo
python -m app.modules.module_4.demo
```

## Testler

Tüm testleri depo kök klasöründen çalıştırın:

```bash
python -m pytest -q
```

Tek bir modülün testlerini çalıştırmak için, örneğin Modül 1:

```bash
python -m pytest -q tests/test_module_1.py
```

## Modüller

| Modül | Klasör | Sorumluluk |
|---|---|---|
| Depo yönetimi | `app/modules/module_1` | Ürün, stok miktarı, raf ve depo bölümlerinin yönetimi; kritik stok, kapasite ve sevkiyat uygunluğu kontrolleri |
| Sipariş yönetimi | `app/modules/module_2` | Sipariş oluşturma, tutar hesaplama, durum geçişleri ve stokla etkileşim |
| Kargo yönetimi | `app/modules/module_3` | Kargo türleri, ücret hesaplama, kabul ve teslimat durumlarının takibi |
| İade yönetimi | `app/modules/module_4` | İade talepleri, uygunluk incelemesi, durum geçişleri ve geri ödeme hesaplama |

Her modülde kendi alanına ait sınıflar ve iş kuralları bulunur. `tests/` klasöründe modül testleri yer alır.

## Ana senaryo

`main.py`, modüller arası örnek akışı çalıştırır:

1. Ürünler depoya eklenir ve stok bilgileri hazırlanır.
2. Siparişler oluşturulup onaylanırken stok kontrol edilir ve stok güncellenir.
3. Paketlenen siparişler için kargo kayıtları oluşturulur.
4. İade talepleri incelenir; onaylanan ve yeniden stoğa alınabilir ürünler depoya eklenir.
5. Modüllerin hata yönetimi ve depo özeti gösterilir.

## Proje yapısı

```text
.
├── app/
│   └── modules/
│       ├── module_1/       # Depo yönetimi
│       ├── module_2/       # Sipariş yönetimi
│       ├── module_3/       # Kargo yönetimi
│       └── module_4/       # İade yönetimi
├── tests/
│   ├── test_module_1.py
│   ├── test_module_2.py
│   ├── test_module_3.py
│   └── test_module_4.py
├── main.py                 # Modüller arası ana senaryo
├── github.txt              # Ekip ve GitHub repo bilgileri
└── README.md
```
