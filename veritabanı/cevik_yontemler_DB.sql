-- Veritabanını oluşturma
CREATE DATABASE CevikHikayeProjesi;
GO

USE CevikHikayeProjesi;
GO

-- Hikaye ve proje verilerini tutacak ana tablo
CREATE TABLE Hikayeler (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    Konu NVARCHAR(255) NOT NULL,                  -- Kullanıcıya verilen veya girilen ana konu
    OlusturulanPrompt NVARCHAR(MAX),               -- LLM'e gönderilen prompt (1. Story)
    HikayeMetni NVARCHAR(MAX) NOT NULL,            -- LLM'den dönen ve kaydedilen hikaye (2. Story)
    GorselYollari NVARCHAR(MAX),                  -- Üretilen en az 3 görselin dosya yolları (3. Story)
    SesYolu NVARCHAR(500),                        -- Oluşturulan ses dosyasının yolu (4. Story)
    VideoYolu NVARCHAR(500),                      -- Nihai videonun dosya yolu (5, 6, 7. Story)
    OlusturulmaTarihi DATETIME DEFAULT GETDATE()  -- Kaydın oluşturulma zamanı
);