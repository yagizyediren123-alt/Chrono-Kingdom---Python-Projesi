# CHRONO KINGDOM: Krallığın Kalbi

Python ve **pygame-ce** ile yazılmış 2D piksel art aksiyon-platform oyunu.
Kahraman **Wade Chrono Santess**, 10 bölümlük bir mağara ve lav dünyasında ilerler; 5. bölümde Zaman Bekçisi **Chronos** ile savaşır.

## Çalıştırma

1. Python 3.10 veya üstü kurulu olmalı (python.org).
2. `Oyunu Baslat.bat` dosyasına çift tıklayın. Gerekli kütüphaneyi kurar ve oyunu açar.

Elle çalıştırmak için:

```
pip install -r requirements.txt
python macera.py
```

## Kullanılan teknolojiler

| Araç | Ne için |
|---|---|
| Python 3 | Bütün oyun kodu |
| pygame-ce | Pencere, çizim, ses, klavye/fare |
| PyInstaller | Oyunu tek bir `.exe` dosyasına çevirmek için (bu klasörde gerekli değil) |

## Dosya yapısı

| Dosya | Görevi |
|---|---|
| `macera.py` | Ana dosya: oyun döngüsü, fizik, çarpışma, oyuncu, düşmanlar, boss, bölüm üretimi, kamera, ışıklandırma, arayüz |
| `intro.py` | Açılış hikayesi ve diyalog kutuları |
| `kamp.py` | Bölümler arası market odası: alışveriş, yürüme, giriş animasyonu |
| `envanter.py` | Envanter ekranı |
| `hud.py` | Can ve mana küreleri |
| `tuslar.py` | Tuş atamaları (ayarlardan değiştirilebilir) |
| `pixfont.py` | Piksel yazı tipi |
| `sfx.py` | Ses efektleri ve müzikleri kodla üretir (`sesler/` klasörü) |
| `tiles.py` | Zemin, duvar ve arka plan çizimleri |
| `magara.py` | Mağara bölümlerinin süslemeleri: meşale, fener, vagon, sarkıt |
| `lav.py` | Lav bölümleri: lav havuzu, lav şelalesi, ateş fışkırtan delikler, damlayan lav |
| `lavmob.py` | Lav bölümlerinin düşmanları ve yapay zekaları |
| `mobs.py` | Mağara düşmanlarının animasyonlarını yükler |
| `yeni_stil.py`, `ozgun_dusmanlar.py`, `paltolu_asker.py` | Kodla çizilen karakterler, yarasalar ve düşman efektleri |
| `wade.py` | Wade'in animasyonları (silah türüne göre) |
| `chronos.py` | Chronos boss'unun animasyonları |
| `saat.py` | Chronos'un saat odası (5. bölüm arenası) |
| `sahne.py` | Chronos yenildikten sonraki ara sahne |
| `assets/` | Piksel art görseller |
| `sesler/` | Müzik ve ses efektleri |

## Oyun sistemleri

- **Bölüm üretimi:** Her bölüm rastgele ama tekrar edilebilir şekilde üretilir (çukurlar, platformlar, tırmanma alanları, tuzaklar, sandıklar). 1–5 mağara, 6–10 lav bölümü.
- **Hareket:** Koşma, çift zıplama, atılma (dash), aşağı vuruşla sekme.
- **Savaş:** Yakın dövüş, blok, yay ile ok atma; düşmanlarda yanma, zehir, donma ve elektrik etkileri.
- **Silahlar:** Kılıç, Kırmızı Kılıç, Savaşın Kudreti (çekiç), Yay, Aslanın Yayı, Buzun Yayı, Kraliyet Sancağı. Her özel silahın bir yeteneği var: Dönüş, Aslan Kükremesi, Buz Yağmuru, Süvari Hücumu.
- **Oklar:** Normal, Ateş, Buz, Zehir, Elektrik.
- **Gelişim:** Deneyim puanı ve seviye atlama, altın, market, zırh parçaları, can ve mana iksirleri.
- **Boss (Chronos):** Hücum, sıçrama, enerji topları, zamanı durdurma; yenilince kristale dönüşür, 3 vuruşla kırılmazsa zamanı geri sarar; ölünce ara sahne oynar.
- **Görsel:** Dinamik ışıklandırma, parçacıklar, ekran sarsıntısı, paralaks arka plan.
- **Ses:** Bütün müzik ve efektler kodla sentezlendi (`sfx.py`).

## Kontroller

| Tuş | İşlev |
|---|---|
| A / D | Hareket |
| Space | Zıpla (iki kez: çift zıplama) |
| Q | Atılma |
| Sol tık | Saldırı |
| Sağ tık | Blok / Yetenek |
| E | Silah değiştir |
| R | Ok seç |
| 1 / 2 | Can / Mana iksiri |
| Tab | Envanter |
| Enter | Hile kodu yaz |
| ESC | Duraklat |

## Hile kodları

Oyun sırasında **Enter**'a basın, kodu yazın ve tekrar **Enter**'a basın. Büyük/küçük harf ve Türkçe karakter fark etmez.

| Kod | Etkisi |
|---|---|
| `bolum 1` … `bolum 10` | O bölüme geçer (ör. `bolum 5` Chronos bölümü, `bolum 6` ilk lav bölümü) |
| `olumsuzluk` | Ölümsüzlüğü açar/kapatır |
| Eşya adı | O eşyayı verir: `Can İksiri`, `Mana İksiri`, `Kırmızı Kılıç`, `Savaşın Kudreti`, `Yay`, `Aslanın Yayı`, `Buzun Yayı`, `Kraliyet Sancağı`, `Ateş Oku`, `Buz Oku`, `Zehir Oku`, `Elektrik Oku`, `Demir Miğfer`, `Demir Göğüslük`, `Demir Eldiven`, `Demir Çizme` |

## Görseller hakkında

`assets/` klasöründeki görseller yalnızca bu oyun için kullanılmaktadır. Lütfen görselleri ayrıca dağıtmayın veya başka projelerde kullanmayın.
