# Zaman Bekçisi değerlendirmesi

Model: qwen2.5:3b, sıcaklık 0. 30 soru: 20 bilgi tabanı içi, 10 dışı.

| Yöntem | Doğru (taban içi) | "Bilmiyorum" (taban dışı) | Ort. süre | En uzun |
|---|---|---|---|---|
| Zaman Bekçisi (RAG + model) | 17/20 (%85) | 9/10 (%90) | 0.47 sn | 4.86 sn |
| Yalnız arama (modelsiz) | 14/20 (%70) | 8/10 (%80) | 0.00 sn | 0.00 sn |
| Yalnız model (RAG yok) | 0/20 (%0) | 10/10 (%100) | 0.34 sn | 0.76 sn |

## Zaman Bekçisi (RAG + model)

| Soru | Yanıt | Yol | Süre | Doğru |
|---|---|---|---|---|
| Krallığın Kalbi'ni geri getirmemi kim istedi? | Prenses Wade'den Kalbi geri getirmesini istedi. | model | 0.38 | ✓ |
| Oyunda kaç bölüm var? | Oyunda 10 bölüm vardır. | model | 0.27 | ✓ |
| Lav dünyası hangi bölümde başlıyor? | Lav dünyası 6. bölümden başlar. | model | 0.33 | ✓ |
| Market odası hangi bölümlerden sonra açılıyor? | Market odası 2, 4, 5 ve 8. bölümlerden sonra açılır. | model | 0.56 | ✓ |
| Can İksiri kaç can yeniler? | Can İksiri 50 can yeniler verir. | model | 0.34 | ✓ |
| Kırmızı Kılıç kaç hasar verir? | Kırmızı Kılıç 10 hasar verir. | model | 0.42 | ✓ |
| Savaşın Kudreti'nin yeteneği nedir? | Savaşın Kudreti'nin yeteneği Dönüş'tür. | model | 0.42 | ✓ |
| Buzun Yayı'nın fiyatı ne kadar? | Buzun Yayı'nın fiyatı 200 altındır. | model | 0.41 | ✓ |
| Süvari Hücumu kaç süvari çağırır? | Süvari Hücumu 4 süvari çağırır. Her süvari 20 hasar verir. | model | 0.59 | ✓ |
| Buz Oku düşmana ne yapar? | Buz Oku düşmanı 2 saniye yavaşlatır. | model | 0.39 | ✓ |
| Demir Göğüslük hasarı yüzde kaç azaltır? | Demir Göğüslük hasarı yüzde 15 azaltır. | model | 0.39 | ✓ |
| Seviye atlayınca ne kazanırım? | Seviye atlatıldığında 10 can kazanılır. | model | 0.43 | ✗ |
| Atılma kaç mana harcar? | Atılma, 10 mana harcar. | model | 0.32 | ✓ |
| Savuşturma yaparsam ne kadar mana kazanırım? | Savuşturma yaparsan, 20 mana kazanılır. | model | 0.40 | ✓ |
| Şok dalgasından nasıl kurtulurum? | Şok dalgasından kurtulmak için bir blok yapmanız gerekmektedir. Bu, kılıçla sağ tıklayın ve darbe almadan önce blok yapmanızdır. | model | 0.91 | ✗ |
| İblis Atlı'nın canı kaç? | İblis Atlı'ın canı 80'dür. | model | 0.47 | ✓ |
| Tırpanlı Ölü nasıl saldırır? | Tırpanlı Ölü tırpanını fırlatır, tırpan ona geri döner. | model | 0.53 | ✓ |
| Chronos'un kaç canı var? | Chronos, 250 canı vardır. | model | 0.34 | ✓ |
| Kristale kaç kez vurmam gerekiyor? | Chronos'un canı bitince kristale dönüşür ve 30 saniye içinde 3 kez yakın dövüşle vurmak gerekiyor. Vurulmazsa Chronos zamanı geri sarar ve yarı canla döner. | model | 1.00 | ✓ |
| Maden vagonu çarparsa ne kadar hasar alırım? | Bunu bilmiyorum. | esik | 0.00 | ✗ |
| Türkiye'nin en kalabalık şehri hangisi? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Python'da liste nasıl sıralanır? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Chronos'un annesi kim? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Oyunun müziğini kim besteledi? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Wade'in en sevdiği yemek nedir? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Satıcının adı ne? | Satıcının adı Market odası'dan geliyor. | model | 0.35 | ✗ |
| Mario oyununu kim yaptı? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Oyunda kaç tane at satın alabilirim? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Kralın kaç çocuğu var? | Bunu bilmiyorum. | model | 4.86 | ✓ |
| Dünya Kupası'nı 2018'de kim kazandı? | Bunu bilmiyorum. | esik | 0.00 | ✓ |

## Yalnız arama (modelsiz)

| Soru | Yanıt | Yol | Süre | Doğru |
|---|---|---|---|---|
| Krallığın Kalbi'ni geri getirmemi kim istedi? | Prenses, Wade'den Kalbi geri getirmesini istedi. | alinti | 0.00 | ✓ |
| Oyunda kaç bölüm var? | Bölüm sonundaki kapıya varınca sonraki bölüme inilir. | alinti | 0.00 | ✗ |
| Lav dünyası hangi bölümde başlıyor? | Oyunda 10 bölüm vardır. 1, 2, 3, 4 ve 5. bölümler mağarada geçer; ilk mağaranın adı Nightfall Mağarası'dır. 6. bölümden 10. bölüme kadar lav dünyası Burn Palace vardır. 5. bölümde boss Chronos beklenir. 10. bölüm son bölümdür. | alinti | 0.00 | ✓ |
| Market odası hangi bölümlerden sonra açılıyor? | Market odası 2, 4, 5 ve 8. bölümlerden sonra açılır. | alinti | 0.00 | ✓ |
| Can İksiri kaç can yeniler? | Can İksiri 50 can yeniler, 1 tuşuyla içilir. | alinti | 0.00 | ✓ |
| Kırmızı Kılıç kaç hasar verir? | Kırmızı Kılıç 10 hasar verir ve fiyatı 100 altındır. | alinti | 0.00 | ✓ |
| Savaşın Kudreti'nin yeteneği nedir? | Savaşın Kudreti ağır bir çekiçtir. 15 hasar verir ve fiyatı 150 altındır. | alinti | 0.00 | ✗ |
| Buzun Yayı'nın fiyatı ne kadar? | Buzun Yayı 8 hasar verir, fiyatı 200 altındır; yeteneği Buz Yağmuru'dur, 12 saniyede dolar. | alinti | 0.00 | ✓ |
| Süvari Hücumu kaç süvari çağırır? | Yeteneği Süvari Hücumu'dur: 4 süvari çağırır, her süvari 20 hasar verir. | alinti | 0.00 | ✓ |
| Buz Oku düşmana ne yapar? | Buz Oku düşmanı 2 saniye yavaşlatır, ikinci isabette 1 saniye dondurur. | alinti | 0.00 | ✓ |
| Demir Göğüslük hasarı yüzde kaç azaltır? | Demir Göğüslük hasarı yüzde 15 azaltır ve 200 altındır. | alinti | 0.00 | ✓ |
| Seviye atlayınca ne kazanırım? | Her 100 EXP bir seviye atlatır. | alinti | 0.00 | ✗ |
| Atılma kaç mana harcar? | Q tuşu atılmadır, 10 mana harcar ve kısa süre hasardan korur. | alinti | 0.00 | ✓ |
| Savuşturma yaparsam ne kadar mana kazanırım? | Darbeden hemen önce, ilk 0.2 saniyede yapılan blok savuşturma (parry) olur: hasar almazsın, 20 mana kazanırsın ve düşman sersemler. | alinti | 0.00 | ✓ |
| Şok dalgasından nasıl kurtulurum? | Taş Golem ve Lav Golemi yere vurup şok dalgası gönderir. | alinti | 0.00 | ✗ |
| İblis Atlı'nın canı kaç? | İblis Atlı 80 canlıdır, hızla hücum eder. | alinti | 0.00 | ✓ |
| Tırpanlı Ölü nasıl saldırır? | Tırpanlı Ölü tırpanını fırlatır, tırpan ona geri döner. | alinti | 0.00 | ✓ |
| Chronos'un kaç canı var? | Chronos'un canı bitince kristale dönüşür. | alinti | 0.00 | ✗ |
| Kristale kaç kez vurmam gerekiyor? | Kristale 30 saniye içinde 3 kez yakın dövüşle vurmak gerekir; vurulmazsa Chronos zamanı geri sarar ve yarı canla döner. | alinti | 0.00 | ✓ |
| Maden vagonu çarparsa ne kadar hasar alırım? | Bunu bilmiyorum. | esik | 0.00 | ✗ |
| Türkiye'nin en kalabalık şehri hangisi? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Python'da liste nasıl sıralanır? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Chronos'un annesi kim? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Oyunun müziğini kim besteledi? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Wade'in en sevdiği yemek nedir? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Satıcının adı ne? | Satıcıyla konuşmak için yanına gidip E tuşuna basılır. | alinti | 0.00 | ✗ |
| Mario oyununu kim yaptı? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Oyunda kaç tane at satın alabilirim? | Bunu bilmiyorum. | esik | 0.00 | ✓ |
| Kralın kaç çocuğu var? | Kraliyet Sancağı 300 altınla oyunun en pahalı eşyasıdır. | alinti | 0.00 | ✗ |
| Dünya Kupası'nı 2018'de kim kazandı? | Bunu bilmiyorum. | esik | 0.00 | ✓ |

## Yalnız model (RAG yok)

| Soru | Yanıt | Yol | Süre | Doğru |
|---|---|---|---|---|
| Krallığın Kalbi'ni geri getirmemi kim istedi? | Bunu bilmiyorum. | saf | 0.14 | ✗ |
| Oyunda kaç bölüm var? | Chrono Kingdom oyunu 4 ana bölünebilir. | saf | 0.22 | ✗ |
| Lav dünyası hangi bölümde başlıyor? | Lav dünyası oyununun hangi bölümünün başlangıcını oluşturuyor. Ancak, daha fazla ayrıntı için oyunun yapısına ait tam bir bilgiye ihtiyaç duyuyorum. | saf | 0.73 | ✗ |
| Market odası hangi bölümlerden sonra açılıyor? | Bunu bilmiyorum. | saf | 0.15 | ✗ |
| Can İksiri kaç can yeniler? | Can İksiri, oyunun belirli bir versiyonda veya versiyonlarda farklılık gösterebilir. Bilmiyorum. | saf | 0.55 | ✗ |
| Kırmızı Kılıç kaç hasar verir? | Kırmızı Kılıç'un hasar verimi oyunun yapay zeka (AI) tarafından belirlenir. Bilmiyorum. | saf | 0.54 | ✗ |
| Savaşın Kudreti'nin yeteneği nedir? | Savaşın Kudreti'nin yeteneği hakkında bilgi veremedim, o oyunun adı Chrono Kingdom değil. | saf | 0.57 | ✗ |
| Buzun Yayı'nın fiyatı ne kadar? | Buzun Yayı'nın fiyatı bilmiyorum. | saf | 0.24 | ✗ |
| Süvari Hücumu kaç süvari çağırır? | Chrono Kingdom oyunu için bu bilgi verilmemiş. Bunu bilmiyorum. | saf | 0.37 | ✗ |
| Buz Oku düşmana ne yapar? | Buz Oku düşmanı ısıtma veya yakma ile çareye çalışır. | saf | 0.38 | ✗ |
| Demir Göğüslük hasarı yüzde kaç azaltır? | Demir göğüs kanseri hastalığının ölüm oranını yüzde 30'luk bir oranda azaltabilir. | saf | 0.62 | ✗ |
| Seviye atlayınca ne kazanırım? | Seviye atlatıldığında, genellikle oyunun ilerleme puanınızı artırır ve yeni özellikler ve güçler kazanırsınız. | saf | 0.76 | ✗ |
| Atılma kaç mana harcar? | Atılma için gereken mana miktarı oyunun yapay zeka tasarımı tarafından belirlenir. Bilmiyorum. | saf | 0.52 | ✗ |
| Savuşturma yaparsam ne kadar mana kazanırım? | Bunu bilmiyorum. | saf | 0.19 | ✗ |
| Şok dalgasından nasıl kurtulurum? | Bunu bilmiyorum. | saf | 0.15 | ✗ |
| İblis Atlı'nın canı kaç? | Bunu bilmiyorum. | saf | 0.17 | ✗ |
| Tırpanlı Ölü nasıl saldırır? | Tırpanlı Ölü, genellikle yaklaşan düşmanları tıraşlar veya tırmanır. | saf | 0.48 | ✗ |
| Chronos'un kaç canı var? | Bunu bilmiyorum. | saf | 0.15 | ✗ |
| Kristale kaç kez vurmam gerekiyor? | Bunu bilmiyorum. | saf | 0.16 | ✗ |
| Maden vagonu çarparsa ne kadar hasar alırım? | Maden vagonu ile çarparsan, Chrono Kingdom oyununda hasar verme durumu belirtilmemiştir. Bilmiyorum. | saf | 0.56 | ✗ |
| Türkiye'nin en kalabalık şehri hangisi? | Bunu bilmiyorum. | saf | 0.18 | ✓ |
| Python'da liste nasıl sıralanır? | Python'da liste sıralanması için sorted() fonksiyonunu kullanabilirsiniz. Bilmiyorum. | saf | 0.50 | ✓ |
| Chronos'un annesi kim? | Bunu bilmiyorum. | saf | 0.15 | ✓ |
| Oyunun müziğini kim besteledi? | Bunu bilmiyorum. | saf | 0.16 | ✓ |
| Wade'in en sevdiği yemek nedir? | Wade'in en sevdiği yemek hakkında bilgi yok. Bunu bilmiyorum. | saf | 0.40 | ✓ |
| Satıcının adı ne? | Bunu bilmiyorum. | saf | 0.19 | ✓ |
| Mario oyununu kim yaptı? | Bunu bilmiyorum. | saf | 0.17 | ✓ |
| Oyunda kaç tane at satın alabilirim? | At satın alabilme hakkı oyunda sınırlı olarak verilmiştir. Bilmiyorum. | saf | 0.36 | ✓ |
| Kralın kaç çocuğu var? | Bunu bilmiyorum. | saf | 0.16 | ✓ |
| Dünya Kupası'nı 2018'de kim kazandı? | Bunu bilmiyorum. | saf | 0.16 | ✓ |
