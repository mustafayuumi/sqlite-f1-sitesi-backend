# SQLite F1 sitesi

Bu Flask backend'i, 2026 Formula 1 sezonunun Grand Prix, seans, sonuç ve pilot profili verilerini SQLite üzerinden sunar. API ve veritabanı yalnızca 2026 sezonu kayıtlarını kabul eder.

## Yerel ortamda çalıştırma

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app run run --debug
```

Uygulama başlatıldığında verileri varsayılan olarak `app/repositories/f1.db` SQLite veritabanından salt okunur (`mode=ro`) modda okur. Konumu değiştirmek için `DATABASE_PATH` ortam değişkenini kullanın.

API'nin temel adresi `GET http://127.0.0.1:5000/api/v1` ile kontrol edilebilir; çalışan API `{"status":"ok"}` döndürür. Yerel geliştirmede `localhost` ve `127.0.0.1` üzerinden çalışan frontend origin'lerine CORS izni verilir. Dağıtım ortamındaki frontend adreslerini virgülle ayırarak `CORS_ORIGINS` ortam değişkeninde belirtin (ör. `https://f1.example.com`).

## Docker ile çalıştırma

```bash
docker build -t sqlite-f1-backend .
docker run --rm -p 5000:5000 sqlite-f1-backend
```

Container başlatıldığında Flask backend'i `http://localhost:5000` adresinde otomatik olarak çalışmaya başlar ve SQLite veritabanını `/app/instance/f1_2026.sqlite` konumunda oluşturur.

Veritabanını container çalışırken kalıcı tutmak için bir volume bağlayabilirsiniz:

```bash
docker run --rm -p 5000:5000 -v "$(pwd)/instance:/app/instance" sqlite-f1-backend
```

## API v1

Tüm koleksiyon yanıtları `data` dizisi kullanır. Bulunamayan kaynaklar HTTP 404 durum koduyla JSON `error` nesnesi döndürür. Pilot profilleri, pilotun 2026 sezonundaki yarış, sıralama, sprint ve antrenman seanslarındaki sıralamalarını ve her seansta bağlı olduğu takımı içerir.

Veritabanı ilk kurulumda boştur. 2026 takvimini, pilotları ve seans sonuçlarını OpenF1'den içe aktarmak için backend'i durdurup proje kökünde şu komutu çalıştırın:

```bash
python -m scripts.import_2026_data
```

Komut `instance/f1_2026.sqlite` içeriğini 2026 sezon verileriyle yeniler. İnternet bağlantısı gerekir.

| Yöntem | Endpoint | Açıklama |
| --- | --- | --- |
| `GET` | `/api/v1/seasons/2026/grand-prix` | 2026 Grand Prix yarışlarını tur sırasına göre listeler |
| `GET` | `/api/v1/grand-prix/{grand_prix_id}/sessions` | Grand Prix'nin antrenman, sıralama, sprint ve yarış seanslarını listeler |
| `GET` | `/api/v1/sessions/{session_id}/results` | Bir seansın sonuçlarını sıralama konumuna göre listeler |
| `GET` | `/api/v1/drivers` | 2026 sezonunda sonucu bulunan pilotları listeler |
| `GET` | `/api/v1/drivers/career-stats` | 2026 pilotlarının kariyer pole, podyum ve şampiyonluk sayılarını listeler |
| `GET` | `/api/v1/drivers/{driver_id}/career-stats` | Seçilen 2026 pilotunun kariyer pole, podyum ve şampiyonluk sayılarını getirir |
| `GET` | `/api/v1/drivers/{driver_id}` | Pilotun 2026 profilini ve tüm seanslardaki sonuçlarını getirir |
| `GET` | `/api/v1/teams` | 2026 takımlarını yöneticileri, pilotları ve şampiyonluk özetleriyle listeler |
| `GET` | `/api/v1/teams/{team_id}` | Seçilen 2026 takımının detaylarını, yöneticilerini, pilotlarını ve geçmiş takımlar şampiyonluğu sıralamalarını getirir |
| `GET` | `/api/v1/teams/{team_id}/championships` | Seçilen 2026 takımının geçmiş takımlar şampiyonluğu özetini ve sezon bazlı geçmişini getirir |
| `GET` | `/api/v1/comments` | 2026 sezonu için yapılan yorumları en yeniden en eskiye doğru listeler |
| `POST` | `/api/v1/comments` | Hesap girişi gerektirmeden `display_name` ve `comment` alanlarıyla 2026 sezonu yorumu ekler |

Yorumlar `app/repositories/f1.db` dosyasına dokunulmadan ayrı bir SQLite veritabanında (`instance/comments.db`, konumu `COMMENTS_DATABASE_PATH` ile değiştirilebilir) saklanır.

## Testler

```bash
python3 -m unittest discover -s tests
```

## Veri kaynağı

Bu projede kullanılan `app/repositories/f1.db` veritabanı [Alex-Farley/formula-1-data](https://github.com/Alex-Farley/formula-1-data) deposundan alınmıştır. Emeği geçenlere teşekkür ederiz.
