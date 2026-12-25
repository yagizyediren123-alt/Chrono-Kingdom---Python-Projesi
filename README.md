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

### Zaman Bekçisi için yerel model (isteğe bağlı)

Market odasındaki Eski Zaman Bekçisi, bilgisayarda çalışan bir dil modeliyle cevap verir. [Ollama](https://ollama.com) kurulduktan sonra bir kez:

```
ollama pull qwen2.5:3b
```

Ollama yoksa oyun yine çalışır; Bekçi modelsiz, bilgi tabanından alıntıyla cevap verir. Başka model denemek için `CHRONO_MODEL` ortam değişkeni kullanılır.

### Testler, değerlendirme, paketleme

| Komut | Ne yapar |
|---|---|
| `python -m unittest` | Otomatik testler |
| `python degerlendirme/degerlendir.py` | Bekçi'yi 30 soruyla değerlendirir, `sonuclar.md` yazar |
| `python degerlendirme/kare_hizi.py` | Kare süresini pencere açmadan ölçer (`--pencere` ile gerçek pencerede) |
| `Oyun Testi.bat` | Oyunu test eden kişinin adıyla açar; bölüm, ölüm, süre ve FPS kaydeder |
| `paketle.bat` | `dist/ChronoKingdom.exe` dosyasını üretir |

## Rapor ve video

- [Final raporu](teslim/Final_Raporu.docx)
- [Literatür taraması](teslim/Literatur_Taramasi.docx)
- [Oynanış videosu](teslim/Oynanis_Videosu.mp4): oyunun kendi koduyla, otomatik bir oynatıcıyla kaydedildi

## Kullanılan teknolojiler

| Araç | Ne için |
|---|---|
| Python 3 | Bütün oyun kodu |
| pygame-ce 2.5.8 | Pencere, çizim, ses, klavye/fare |
| Ollama + qwen2.5:3b | Zaman Bekçisi'nin cevapları ve zorluk önerisi (yerel, isteğe bağlı) |
| SQLite (Python içinde) | Oyun testi kayıtları |
| PyInstaller | Oyunu tek bir `.exe` dosyasına çevirmek için (bu klasörde gerekli değil) |

## Dosya yapısı

| Dosya | Görevi |
|---|---|
| `macera.py` | Ana dosya: oyun döngüsü, savaş, düşman ve boss davranışı, kamera, ışıklandırma, arayüz |
| `ayarlar.py` | Sabitler: fizik değerleri, silahlar, fiyatlar, düşman canları |
| `fizik.py` | Hareket ve çarpışma |
| `bolum.py` | Bölüm üretimi |
| `oyuncu.py`, `varliklar.py` | Oyuncu; düşman, boss ve mermi sınıfları |
| `arama.py` | Bilgi tabanında TF-IDF arama |
| `bekci.py` | Eski Zaman Bekçisi: arama + yerel model, ayrı iş parçacığında |
| `zorluk.py` | Zorluk ajanı: model önerir, kod sınırlar içinde uygular |
| `kayit.py` | Oyun testi kayıtları (SQLite) |
| `bilgi_tabani/` | Bekçi'nin 19 kısa belgesi |
| `tests/` | Otomatik testler |
| `degerlendirme/` | 30 soruluk değerlendirme ve kare hızı ölçümü |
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
- **Eski Zaman Bekçisi:** Market odasındaki kristale yaklaşıp E'ye basınca oyun hakkında soru sorulur. Yalnız bilgi tabanından cevap verir, bulamazsa "Bunu bilmiyorum" der.
- **Uyarlanan zorluk:** Bölüm sonunda ölüm sayısı ve kalan cana göre düşman canı ve hasarı 0,1'lik adımlarla (0,7–1,3 arası) değişir. Ayarlardan kapatılabilir.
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

## Kaynaklar ve lisans

| Varlık | Kaynak | Lisans / kullanım |
|---|---|---|
| Karakterler: Wade, prenses, satıcı, Chronos (`wade`, `canli`, `chronos`, `ana_kotu`) | Taslaklar Yağız Çimtay'a ait, Claude yardımıyla çizildi | Proje sahibine ait, izinsiz dağıtılamaz |
| Düşmanlar (`moblar`, `lav_moblar`) | Aynı | Aynı |
| Sahne ve bölüm görselleri (`market_oda`, `chronos_sahne`, `dalis`, `lav`, `menu`) | Aynı | Aynı |
| Silah simgeleri, prenses ve kalp simgesi (`assets/*.png`, `kalp.ico`) | Aynı | Aynı |
| Zemin, duvar, arka plan, parçacıklar | Kodla çizilir (`tiles.py`, `magara.py`, `lav.py`, `yeni_stil.py`) | Proje kodunun parçası |
| Yazı tipi | Kodla tanımlı (`pixfont.py`) | Proje kodunun parçası |
| Müzik ve ses efektleri | Kodla sentezlenir (`sfx.py`), hazır ses dosyası kullanılmadı | Proje kodunun parçası |
| pygame-ce | pygame-community | LGPL |
| Ollama | ollama.com | MIT |
| qwen2.5:3b modeli | Alibaba Cloud (Qwen) | [Qwen Research License](https://ollama.com/library/qwen2.5:3b/blobs/b5c0e5cf74cf): yalnız ticari olmayan kullanım. Depoda yer almaz, kullanıcı indirir |

## Yapay zekâ kullanım beyanı

Bu projede yapay zekâ aracı olarak Claude (Anthropic) kullanıldı. **Kod:** oyunun kodu, testler ve değerlendirme betikleri Claude yardımıyla yazıldı. **Görseller:** taslaklar öğrenciye aittir, son çizimler Claude yardımıyla yapıldı. **Sesler:** hazır ses ya da ses üreten bir yapay zekâ kullanılmadı; sesleri, Claude yardımıyla yazılan `sfx.py` kodla üretir. **Belgeler:** README, bilgi tabanı ve final raporu Claude yardımıyla hazırlandı. Oyunun içinde ayrıca yerel bir dil modeli (qwen2.5:3b) çalışır; yalnız Zaman Bekçisi'nin cevapları ve zorluk önerisi için kullanılır.
