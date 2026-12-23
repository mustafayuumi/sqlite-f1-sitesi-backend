# Kullanıcı istemleri

## 1. Flask ile F1 2026 backend'i

> ilk olarak her promptta sana yazacağım adımları promptla beraber uyuglayacaksın.
> propmt.md isimli bir dosyada yazdığım promptları depola
> ai_yapti.md isimli dosyada kendi ilerlemeni kaydet yaptığın her adımda ne yaptığnı oraya yaz, başka bir ai ile veya başka bir chat ile projeyi açtığımda o dosya ile yapılmış adımları anlayabileceğin şekilde yaz. her adımda bunları uygulayacaksın.
>
> şimdi ilk adımı veriyorum f1 2026 sezonu gplerinin yarış sonuçlarını, sıralama turları sonuçlarını, antrenman turları sonuçlarını gösteren bir site için backend hazırlayacağız. yazarken python flask kullanacaksın. endpoint taslağı kafamda yok ama endpointler ingilizce olacak ve restapi standartlarında olacak. modüler yapıya önem veriyorum dosyaları olabildiğince ayrık modüller olarak yaz

## 2. Yalnızca 2025 sezonu ve pilot sayfaları

> yalnızca 2025 sezonu gpleri için olacak başka sezonlar olmayacak bir de o sezon yarışan pilotların da kendi sayfaları olacak o sayfada o pilotların takımları, yarışlardaki sıralamaları sıralam turlarındaki sıralamalar antrenman turlarındaki sıralamaları yer alacak

## 3. Markdown dosyalarını Türkçe yaz

> markdownları türkçe yaz

## 4. Flask ve Python için .gitignore

> Flask ve Python için gerekli gitignore dosyasını hazırla
> Kök dizine Python önbelleklerini, sanal ortamları, Flask instance verilerini, yerel ortam dosyalarını ve test/build çıktılarını yok sayan `.gitignore` dosyası eklendi. Kurallar `git check-ignore` ile doğrulandı.

## 5. Dockerfile ve 2026 sezonu doğrulaması

> daha önce yazdığım promptları prompt.md dosyasında belirttim, her promptta yapılmasını istediğim taleplerimi aynen uygula. Ardından backendi çalıştırmak için gerekli olan bağımlılıkları içeren bir docker file hazırla. Containerı çalıştırdığımda backend çalışmaya başlayacak. api 2026 sezonu istatistikleri için olacak 2025 değil geçmişte 2025 yazanları dikkate alma 2026 olacak

## 6. `f1.db` veritabanına bağlama

> repository klasörü içine f1.db isimli bir veritabanı dosyası attım, o veritabanı dosyasından gerekli bilgileri alarak apiyi 2026 sezonu istatistiklerini gösterecek şekilde güncelle

## 7. Pilot kariyer istatistikleri endpoint'leri

> 2026 sezonu pilotlarının kariyerlerindeki pole sayılarını, şampiyonluk sayılarını, podyum sayılarını döndüren endpointler de hazırla

## 8. 2026 takımlar sayfası endpoint'leri

> bir de 2026 sezonuna katılan takımlar için bir endpoint hazırla katılan takımların listesini döndürsün frontendde takımlar sayfası hazırlayacağım takımların yöneticileri ve pilotları görünecek ve takımın geçmiş takımlar şampiyonluğu istatistikleri görünecek ihtiyaç duyacağım endpointleri hazırla

## 9. `f1.db` veri kaynağı atfı

> f1.db veritabanını https://github.com/Alex-Farley/formula-1-data
> reposundan kullandım. bu repoya credit ver readmeye ekle

## 10. README bölüm sıralaması

> readmede yerel ortamda çalıştırmanın altına docker ile çalıştırma başlığnı ekle ondan sonra api endpointlerini göstersin yerlerini değiştir

## 11. 2026 sezon yorumları sayfası endpoint'leri

> prompt.md dosyasındaki geçmiş promptlarda her promptta yapılması gereken şeyleri yazdım onları uygulamaya devam et, ek bir sayfa olarak sezon yorumları sayfası yapıcam formdan görünecek ad ve yorum girecekler. ihtiyacım olan backend endpointlerini hazırla, f1 veritabanına dokunma yeni bir sqlite veritabanı ile yap. hesapla giriş yapma olmayacak sadece görünecek ad ve yorum yazıp yorum gönderecek.

## 12. Yorum endpoint yollarının sadeleştirilmesi

> comment endpointleri seasons/2026 şeklinde olmasın /api/v1/comments şeklinde olsun


