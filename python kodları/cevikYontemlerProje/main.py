import os
import pyodbc
from google import genai
from dotenv import load_dotenv

# .env dosyasındaki gizli API anahtarını yükle
load_dotenv()

# YENİ KÜTÜPHANE İLE GEMINI İSTEMCİSİNİ BAŞLAT
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def veritabanina_kaydet(konu, prompt, hikaye_metni):
    """Üretilen hikayeyi MSSQL veritabanına kaydeder (Story 2)"""

    # MSSQL Bağlantı dizesi (Kendi bilgisayarına göre SERVER adını düzenle)
    conn_str = (
        r'DRIVER={ODBC Driver 17 for SQL Server};'
        r'SERVER=.\SQLEXPRESS;'
        r'DATABASE=CevikHikayeProjesi;'
        r'Trusted_Connection=yes;'
    )

    try:
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()

        sql_sorgu = """
        INSERT INTO Hikayeler (Konu, OlusturulanPrompt, HikayeMetni)
        VALUES (?, ?, ?)
        """

        cursor.execute(sql_sorgu, (konu, prompt, hikaye_metni))
        conn.commit()

        print("✅ Başarılı: Hikaye veritabanına kaydedildi! (Story 2 Tamamlandı)")

    except Exception as e:
        print("❌ Veritabanı Hatası:", e)
    finally:
        if 'conn' in locals():
            conn.close()


def hikaye_olustur():
    """Konsoldan konu alıp yeni Gemini kütüphanesi ile hikaye üretir (Story 1)"""

    print("--- 📚 Çevik Hikaye Üreticisi (Yeni Gemini Altyapısı) ---")
    konu = input("Lütfen hikaye için bir konu girin: ")

    sistem_promptu = "Sen yaratıcı bir yazarsın. Sana verilen konu hakkında eğitici, etkileyici ve akıcı, yaklaşık 3 paragraf uzunluğunda bir hikaye yaz."
    kullanici_promptu = f"Konu: {konu}. Lütfen bu konu hakkında bir hikaye oluştur."

    tam_prompt = f"{sistem_promptu}\n\n{kullanici_promptu}"

    print("\n⏳ Gemini hikayeyi yazıyor, lütfen bekleyin...")

    try:
        # Yeni kütüphanenin güncel model çağrısı
        response = client.models.generate_content(
            model='gemini-2.5-flash',  # En hızlı ve güncel model
            contents=tam_prompt
        )
        hikaye_metni = response.text

        print("\n✨ Hikaye Oluşturuldu:\n")
        print(hikaye_metni)
        print("\n------------------------------------------------\n")

        # Oluşan metni veritabanına gönder
        veritabanina_kaydet(konu, tam_prompt, hikaye_metni)

    except Exception as e:
        print("❌ Gemini API Hatası:", e)


if __name__ == "__main__":
    hikaye_olustur()