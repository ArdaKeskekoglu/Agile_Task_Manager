# Çevik Yöntemler ve Yapay Zeka Entegrasyon Projesi (Agile Task Manager)

Bu proje, yazılım mühendisliği "Çevik Yöntemler (Agile)" süreçlerine uygun olarak geliştirilmiş, modüler bir backend ve yapay zeka entegrasyonu uygulamasıdır. Proje, belirli "Kullanıcı Hikayeleri (User Stories)" üzerinden sprint'lere bölünerek tasarlanmış ve Trello üzerinden yönetilmiştir.

## Projenin Amacı ve Özellikleri
Proje, görsel oluşturma, ses işleme, video düzenleme ve altyazı entegrasyonu gibi ardışık süreçleri yapay zeka destekli modüller halinde yönetmeyi sağlar.
- **Modüler Mimari:** Her bir kullanıcı hikayesi (`story3_gorsel`, `story4_ses` vb.) bağımsız bir Python modülü olarak izole edilmiş ve algoritmik bir düzende çalışacak şekilde geliştirilmiştir.
- **Veritabanı Yönetimi:** Süreçlerin, logların ve verilerin kaydedilmesi/temizlenmesi SQL Server üzerinden yönetilmektedir.
- **Yapay Zeka Entegrasyonu:** İşlemler, **Gemini API** kullanılarak dinamik bir şekilde gerçekleştirilir.

## Kullanılan Teknolojiler
- **Backend:** Python
- **Veritabanı:** SQL Server
- **Yapay Zeka:** Gemini API
- **Proje Yönetimi:** Agile (Scrum/Kanban), Trello

## Dosya ve Klasör Yapısı
Proje, temiz kod (clean code) ve çevik prensiplere uygun olarak organize edilmiştir:
- `main.py`: Projenin ana yürütme ve modül yönetim dosyası.
- `story3_gorsel.py` - `story7_altyazi.py`: Her bir sprint/görev için ayrı ayrı kodlanmış kullanıcı hikayesi modülleri.
- `veritabaniTemizlik.py`: Veritabanı bakım, log yönetimi ve temizlik otomasyonu.
- `/veritaban`: SQL Server tablo yapılarını ve kurulum scriptlerini (`cevik_yontemler_DB.sql`) içeren klasör.
- `/trello`: Projenin çevik yönetim süreçlerini, sprint panolarını ve iş akışını gösteren Trello ekran görüntüleri.

## Kurulum ve Çalıştırma
Projeyi kendi yerel (local) ortamınızda çalıştırmak için aşağıdaki adımları izleyin:

1. **Depoyu Klonlayın:**
   ```bash
   git clone https://github.com/ArdaKeskekoglu/Agile_Task_Manager.git
   ```

2. **Veritabanını Kurun:**
   `/veritaban` klasöründe bulunan SQL script dosyasını SQL Server Management Studio (SSMS) üzerinden çalıştırarak gerekli tablo yapılarını oluşturun.

3. **Çevre Değişkenlerini (API Key) Ayarlayın:**
   Güvenlik nedeniyle API anahtarları kod içerisinde yer almamaktadır. Proje ana dizininde bir `.env` dosyası oluşturun ve Gemini API anahtarınızı aşağıdaki gibi ekleyin:
   ```text
   gemini_api_key=BURAYA_KENDI_API_ANAHTARINIZI_YAZIN
   ```

4. **Projeyi Çalıştırın:**
   Gerekli Python kütüphanelerini yükledikten sonra ana dosyayı çalıştırın:
   ```bash
   python main.py
   ```

## Çevik (Agile) Süreç Yönetimi
Bu proje geliştirilirken başından sonuna kadar Agile prensipleri benimsenmiştir. Görev dağılımı, backlog yönetimi, user story planlamaları ve sprint takipleri Trello üzerinden yapılmıştır. Sürece ait detaylı ekran görüntülerini ve proje akışını `trello` klasörü içerisinde inceleyebilirsiniz.
