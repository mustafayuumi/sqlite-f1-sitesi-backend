# SQLite F1 sitesi

Bu Flask backend'i, 2025 Formula 1 sezonunun Grand Prix, seans, sonuç ve pilot profili verilerini SQLite üzerinden sunar. API ve veritabanı yalnızca 2025 sezonu kayıtlarını kabul eder.

## Yerel ortamda çalıştırma

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app run run --debug
```

Uygulama başlatıldığında veritabanı `instance/f1_2025.sqlite` konumunda oluşturulur. Konumu değiştirmek için `DATABASE_PATH` ortam değişkenini kullanın.

## API v1

Tüm koleksiyon yanıtları `data` dizisi kullanır. Bulunamayan kaynaklar HTTP 404 durum koduyla JSON `error` nesnesi döndürür. Pilot profilleri, pilotun 2025 sezonundaki yarış, sıralama, sprint ve antrenman seanslarındaki sıralamalarını ve her seansta bağlı olduğu takımı içerir.

Veritabanı varsayılan olarak boştur. Sonuçları görebilmek için 2025 takvimini, pilotları ve seans sonuçlarını veritabanına aktarın.

| Yöntem | Endpoint | Açıklama |
| --- | --- | --- |
| `GET` | `/api/v1/seasons/2025/grand-prix` | 2025 Grand Prix yarışlarını tur sırasına göre listeler |
| `GET` | `/api/v1/grand-prix/{grand_prix_id}/sessions` | Grand Prix'nin antrenman, sıralama, sprint ve yarış seanslarını listeler |
| `GET` | `/api/v1/sessions/{session_id}/results` | Bir seansın sonuçlarını sıralama konumuna göre listeler |
| `GET` | `/api/v1/drivers` | 2025 sezonunda sonucu bulunan pilotları listeler |
| `GET` | `/api/v1/drivers/{driver_id}` | Pilotun 2025 profilini ve tüm seanslardaki sonuçlarını getirir |

## Testler

```bash
python3 -m unittest discover -s tests
```
