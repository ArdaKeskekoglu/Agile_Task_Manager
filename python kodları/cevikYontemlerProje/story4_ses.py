import os
import pyodbc
import asyncio
import edge_tts
from dotenv import load_dotenv

# .env dosyasını yükle
load_dotenv()

# Seslerin kaydedileceği ana klasör
ANA_KLASOR = "uretilen_sesler"
if not os.path.exists(ANA_KLASOR):
    os.makedirs(ANA_KLASOR)

# Veritabanı bağlantı ayarı
CONN_STR = (
    r'DRIVER={ODBC Driver 17 for SQL Server};'
    r'SERVER=.\SQLEXPRESS;'
    r'DATABASE=CevikHikayeProjesi;'
    r'Trusted_Connection=yes;'
)


def son_hikayeyi_getir():
    """Veritabanına eklenen en son hikayeyi bulur ve getirir."""
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()

        cursor.execute("SELECT TOP 1 ID, HikayeMetni FROM Hikayeler ORDER BY ID DESC")
        row = cursor.fetchone()
        conn.close()

        if row:
            return row[0], row[1]  # ID ve HikayeMetni
        return None, None
    except Exception as e:
        print("❌ Veritabanı okuma hatası:", e)
        return None, None


async def ses_olustur_async(hikaye_metni, dosya_yolu):
    """edge-tts kütüphanesini kullanarak asenkron olarak ses üretir."""
    # Türkçe ses seçenekleri: 'tr-TR-AhmetNeural' (Erkek) veya 'tr-TR-EmelNeural' (Kadın)
    secilen_ses = "tr-TR-AhmetNeural"

    communicate = edge_tts.Communicate(hikaye_metni, secilen_ses)
    await communicate.save(dosya_yolu)


def veritabanini_guncelle(hikaye_id, ses_yolu):
    """Üretilen ses dosyasının yolunu MSSQL veritabanına işler."""
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()

        sql_sorgu = "UPDATE Hikayeler SET SesYolu = ? WHERE ID = ?"
        cursor.execute(sql_sorgu, (ses_yolu, hikaye_id))
        conn.commit()
        conn.close()

        print("\n🎉 BAŞARILI: Ses yolu veritabanına başarıyla işlendi! (Story 4 Tamamlandı)")
    except Exception as e:
        print("❌ Veritabanı güncelleme hatası:", e)


def ana_surec():
    print("--- 🔊 Çevik Ses Üreticisi (Edge-TTS Altyapısı - Story 4) ---\n")

    # 1. Veritabanından son hikayeyi çek
    h_id, h_metin = son_hikayeyi_getir()

    if h_id and h_metin:
        print(f"📌 Veritabanından Hikaye #{h_id} çekildi.")
        print("⏳ Yapay zeka hikayeyi seslendiriyor, lütfen bekleyin...")

        # Dosya adını belirle
        dosya_adi = os.path.join(ANA_KLASOR, f"hikaye_{h_id}.mp3")

        try:
            # edge-tts asenkron (async) çalıştığı için asyncio ile tetikliyoruz
            asyncio.run(ses_olustur_async(h_metin, dosya_adi))
            print(f"✅ Ses dosyası başarıyla kaydedildi: {dosya_adi}")

            # 3. Veritabanını güncelle
            veritabanini_guncelle(h_id, dosya_adi)

        except Exception as e:
            print("❌ Ses üretimi sırasında bir hata oluştu:", e)
    else:
        print("❌ Veritabanında seslendirilecek hikaye bulunamadı. Önce main.py'yi çalıştırın.")


if __name__ == "__main__":
    ana_surec()