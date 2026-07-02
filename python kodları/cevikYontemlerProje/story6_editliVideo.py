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

        cursor.execute("SELECT TOP 1 ID, GorselYollari, SesYolu FROM Hikayeler ORDER BY ID DESC")
        row = cursor.fetchone()
        conn.close()

        if row and row[1] and row[2]:
            id = row[0]
            gorseller = [yol.strip() for yol in row[1].split(",")]
            ses_yolu = row[2]
            return id, gorseller, ses_yolu

        return None, None, None
    except Exception as e:
        print("❌ Veritabanı okuma hatası:", e)
        return None, None, None


def sinematik_video_olustur(hikaye_id, gorsel_yollari, ses_yolu):
    """Görselleri birbirine yumuşak geçişle (crossfade) bağlayarak video oluşturur."""
    print("🎬 Sinematik (Geçiş Efektli) video montajı başlıyor (Lütfen bekleyin)...")

    dosya_adi = os.path.join(ANA_KLASOR, f"hikaye_{hikaye_id}_editli_video.mp4")

    try:
        # 1. Ses dosyasını yükle ve süresini al
        ses_klibi = AudioFileClip(ses_yolu)
        toplam_sure = ses_klibi.duration

        # 2. GEÇİŞ MATEMATİĞİ
        gecis_suresi = 1.0  # Her resim geçişi 1 saniye sürecek
        gecis_sayisi = len(gorsel_yollari) - 1

        # Resimler birbirinin üstüne bineceği için videonun sesten kısa kalmaması adına
        # eriyen süreleri resimlerin baz süresine ekliyoruz.
        gorsel_basina_sure = (toplam_sure + (gecis_sayisi * gecis_suresi)) / len(gorsel_yollari)

        # 3. Görselleri klip haline getir ve geçiş (fade) ekle
        gorsel_klipleri = []
        for index, yol in enumerate(gorsel_yollari):
            klip = ImageClip(yol).set_duration(gorsel_basina_sure)

            # İlk resim hariç diğer tüm resimlere "içeri doğru yumuşak giriş" efekti ver
            if index > 0:
                klip = klip.crossfadein(gecis_suresi)

            gorsel_klipleri.append(klip)

        # 4. Klipleri birleştir (padding negatif verilerek kliplerin üst üste binmesi sağlanır)
        final_video = concatenate_videoclips(gorsel_klipleri, padding=-gecis_suresi, method="compose")

        # 5. Sesi ekle
        final_video = final_video.set_audio(ses_klibi)

        # 6. Render al
        final_video.write_videofile(
            dosya_adi,
            fps=24,
            codec="libx264",
            audio_codec="aac",
            logger=None
        )

        print(f"\n✅ BAŞARILI: Sinematik video hazırlandı ve kaydedildi -> {dosya_adi}")
        return dosya_adi

    except Exception as e:
        print("❌ Video oluşturma hatası:", e)
        return None


def veritabanini_guncelle(hikaye_id, video_yolu):
    """Üretilen sinematik videonun yolunu veritabanına işler."""
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()

        sql_sorgu = "UPDATE Hikayeler SET VideoYolu = ? WHERE ID = ?"
        cursor.execute(sql_sorgu, (video_yolu, hikaye_id))
        conn.commit()
        conn.close()

        print("🎉 BAŞARILI: Yeni sinematik videonun yolu veritabanına işlendi! (Story 6 Tamamlandı)")
    except Exception as e:
        print("❌ Veritabanı güncelleme hatası:", e)


def ana_surec():
    print("--- 🌟 Çevik Video Yönetmeni (Sinematik Geçişler - Story 6) ---\n")

    h_id, gorseller, ses = son_hikaye_verilerini_getir()

    if h_id:
        print(f"📌 Veritabanından Hikaye #{h_id} verileri çekildi.")
        video_yolu = sinematik_video_olustur(h_id, gorseller, ses)

        if video_yolu:
            veritabanini_guncelle(h_id, video_yolu)
    else:
        print("❌ Gerekli dosyalar veritabanında bulunamadı. Lütfen önce Story 3 ve Story 4'ü çalıştırın.")


if __name__ == "__main__":
    ana_surec()