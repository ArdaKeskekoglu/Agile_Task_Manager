import os
import pyodbc
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips

# Videoların kaydedileceği ana klasör
ANA_KLASOR = "uretilen_videolar"
if not os.path.exists(ANA_KLASOR):
    os.makedirs(ANA_KLASOR)

# Veritabanı bağlantı ayarı
CONN_STR = (
    r'DRIVER={ODBC Driver 17 for SQL Server};'
    r'SERVER=.\SQLEXPRESS;'
    r'DATABASE=CevikHikayeProjesi;'
    r'Trusted_Connection=yes;'
)


def son_hikaye_verilerini_getir():
    """Veritabanından en son hikayenin görsel ve ses yollarını çeker."""
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()

        # En son hikayenin ID, GorselYollari ve SesYolu verilerini al
        cursor.execute("SELECT TOP 1 ID, GorselYollari, SesYolu FROM Hikayeler ORDER BY ID DESC")
        row = cursor.fetchone()
        conn.close()

        if row and row[1] and row[2]:
            id = row[0]
            # Virgülle ayrılmış metni tekrar listeye çevir
            gorseller = [yol.strip() for yol in row[1].split(",")]
            ses_yolu = row[2]
            return id, gorseller, ses_yolu

        return None, None, None
    except Exception as e:
        print("❌ Veritabanı okuma hatası:", e)
        return None, None, None


def video_olustur(hikaye_id, gorsel_yollari, ses_yolu):
    """Görselleri ve sesi birleştirerek MP4 videosu oluşturur."""
    print("🎬 Video montajı başlıyor (Bu işlem bilgisayar hızına göre 1-2 dakika sürebilir)...")

    dosya_adi = os.path.join(ANA_KLASOR, f"hikaye_{hikaye_id}_final_video.mp4")

    try:
        # 1. Ses dosyasını yükle
        ses_klibi = AudioFileClip(ses_yolu)
        toplam_sure = ses_klibi.duration

        # 2. Her bir görselin ekranda kalma süresini hesapla
        gorsel_basina_sure = toplam_sure / len(gorsel_yollari)

        # 3. Görselleri video kliplerine dönüştür
        gorsel_klipleri = []
        for yol in gorsel_yollari:
            # Görseli yükle ve süresini ayarla
            klip = ImageClip(yol).set_duration(gorsel_basina_sure)
            gorsel_klipleri.append(klip)

        # 4. Görselleri uç uca ekle
        final_video = concatenate_videoclips(gorsel_klipleri, method="compose")

        # 5. Sesi videoya ekle
        final_video = final_video.set_audio(ses_klibi)

        # 6. Videoyu bilgisayara dışa aktar (Render)
        # fps=24 sinematik akıcılık sağlar
        final_video.write_videofile(
            dosya_adi,
            fps=24,
            codec="libx264",
            audio_codec="aac",
            logger=None  # Konsoldaki gereksiz render yazılarını gizler
        )

        print(f"\n✅ BAŞARILI: Video hazırlandı ve kaydedildi -> {dosya_adi}")
        return dosya_adi

    except Exception as e:
        print("❌ Video oluşturma hatası:", e)
        return None


def veritabanini_guncelle(hikaye_id, video_yolu):
    """Üretilen videonun yolunu MSSQL veritabanına işler."""
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()

        sql_sorgu = "UPDATE Hikayeler SET VideoYolu = ? WHERE ID = ?"
        cursor.execute(sql_sorgu, (video_yolu, hikaye_id))
        conn.commit()
        conn.close()

        print("🎉 BAŞARILI: Video yolu veritabanına başarıyla işlendi! (Story 5 Tamamlandı)")
    except Exception as e:
        print("❌ Veritabanı güncelleme hatası:", e)


def ana_surec():
    print("--- 🎥 Çevik Video Yönetmeni (MoviePy - Story 5) ---\n")

    # 1. Veritabanından gerekli dosyaların (3 Resim, 1 Ses) yollarını çek
    h_id, gorseller, ses = son_hikaye_verilerini_getir()

    if h_id:
        print(f"📌 Veritabanından Hikaye #{h_id} verileri çekildi.")
        print(f"🖼️ Bulunan Görseller: {len(gorseller)} adet")
        print(f"🔊 Bulunan Ses: {ses}")

        # 2. Videoyu render et
        video_yolu = video_olustur(h_id, gorseller, ses)

        # 3. Eğer video başarıyla üretildiyse yolunu veritabanına kaydet
        if video_yolu:
            veritabanini_guncelle(h_id, video_yolu)
    else:
        print(
            "❌ Gerekli dosyalar veritabanında bulunamadı. Lütfen önce Story 3 ve Story 4'ü çalıştırdığınızdan emin olun.")


if __name__ == "__main__":
    ana_surec()