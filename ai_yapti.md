# Yapay zekâ ilerleme kaydı

Bu dosya, projede tamamlanan işleri ve kararları başka bir yapay zekânın veya sohbetin konuşma geçmişine ihtiyaç duymadan sürdürebilmesi için kaydeder.

## Adım 1 — Flask backend temeli

- Mevcut README dosyasını ve Git çalışma ağacını inceledim. Başlangıçta depoda yalnızca README bulunuyordu ve kaydedilmemiş değişiklik yoktu.
- İlk kullanıcı istemini `prompt.md` dosyasına kaydettim.
- Sezon/Grand Prix, Grand Prix seansları ve seans sonuçları için sürümlü REST API tasarladım:
  - `GET /api/v1/seasons/<season>/grand-prix`
  - `GET /api/v1/grand-prix/<grand_prix_id>/sessions`
  - `GET /api/v1/sessions/<session_id>/results`
- Flask uygulama fabrikası, SQLite şeması ve bağlantı yaşam döngüsü, repository modülleri ve ayrı API blueprint'leri ekledim.
- Gerçek olmayan 2026 takvimi veya yarış sonucu üretmedim. Veritabanı boş oluşturulur; kayıtlar içe aktarılana kadar koleksiyon endpoint'leri boş `data` dizileri döndürür.
- Otomatik endpoint testleri ve kurulum, çalıştırma ve endpoint dokümantasyonu ekledim.
- İlk test çalıştırmasında ortamda Flask bulunmadığı için manifestte tanımlı Flask bağımlılığını kurdum.
- Doğrulama: `python3 -m unittest discover -s tests -v` komutu 4 testi geçti; `git diff --check` başarılı oldu.

## Adım 2 — Yalnızca 2025 sezonu ve pilot sayfaları

- İkinci kullanıcı istemini `prompt.md` dosyasına kaydettim.
- API ve veritabanını yalnızca 2025 sezonunu kabul edecek şekilde sınırladım; başka sezon istekleri 404 döndürür.
- Pilotları ayrı bir tabloda tutacak şekilde şemayı normalize ettim. Pilot profili endpoint'i ve pilot liste endpoint'i ekledim.
- Pilot profili, 2025 sezonundaki yarış, sıralama, sprint ve antrenman seanslarının sonuç/sıralama kayıtlarını ve her seans için takım bilgisini sunar.
- Gerçek 2025 takvim veya sonuç kayıtları uydurmadım; veritabanı bu kayıtlar içe aktarılana kadar boş başlar.
- API endpoint testlerini ve README dokümantasyonunu 2025 ve pilot profili kapsamına göre güncelledim.
- Doğrulama: önceki doğrulama aracı kesildi; düzeltmelerden sonra testler çalıştırılacak.

## Adım 3 — Markdown belgelerini Türkçeleştirme

- Üçüncü kullanıcı istemini `prompt.md` dosyasına kaydettim.
- README ve bu ilerleme kaydını Türkçeye çevirdim; istem arşivindeki bölüm başlıklarını da Türkçeleştirdim.
- Doğrulama: beklemede.
