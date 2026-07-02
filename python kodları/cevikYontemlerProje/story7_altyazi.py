import os
import pyodbc
import textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import VideoFileClip, ImageClip, CompositeVideoClip

# Veritabanı bağlantı ayarı
CONN_STR = (
    r'DRIVER={ODBC Driver 17 for SQL Server};'
    r'SERVER=.\SQLEXPRESS;'
    r'DATABASE=CevikHikayeProjesi;'
    r'Trusted_Connection=yes;'
)


def son_hikaye_verilerini_getir():
    """Veritabanından en son hikayenin metnini ve video yolunu çeker."""
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()

        cursor.execute("SELECT TOP 1 ID, HikayeMetni, VideoYolu FROM Hikayeler ORDER BY ID DESC")
        row = cursor.fetchone()
        conn.close()

        if row and row[1] and row[2]:
            return row[0], row[1], row[2]
        return None, None, None
    except Exception as e:
        print("❌ Veritabanı okuma hatası:", e)
        return None, None, None


def altyazi_klibi_olustur(metin, video_genislik, video_yukseklik, sure):
    """Metni yarı saydam bir arka plana yazar ve MoviePy klibine çevirir."""
    bant_yukseklik = int(video_yukseklik * 0.15)
    img = Image.new('RGBA', (video_genislik, bant_yukseklik), (0, 0, 0, 180))
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except IOError:
        font = ImageFont.load_default()

    # Satırları ayarla
    satirlar = textwrap.wrap(metin, width=50)

    # Metni dikeyde ortalamak için başlangıç noktası hesapla
    toplam_metin_yuksekligi = len(satirlar) * 45
    y_text = (bant_yukseklik - toplam_metin_yuksekligi) / 2

    for satir in satirlar:
        try:
            left, top, right, bottom = draw.textbbox((0, 0), satir, font=font)
            text_width = right - left
        except AttributeError:
            text_width = len(satir) * 20

        x_text = (video_genislik - text_width) / 2
        draw.text((x_text, y_text), satir, font=font, fill="white")
        y_text += 45

    klip = ImageClip(np.array(img)).set_duration(sure)
    return klip.set_position(("center", "bottom"))


def parca_agirligi_hesapla(metin):
    """
    KAYMAYI ÖNLEYEN YENİ MATEMATİK:
    Metnin uzunluğunu ve noktalama işaretlerindeki duraksamaları hesaplar.
    Yapay zeka ses motoru (TTS) noktalama işaretlerinde nefes alır/duraksar.
    Bu yüzden her noktalama işaretine sanki 5 harfmiş gibi ekstra ağırlık süresi veriyoruz.
    """
    agirlik = len(metin)
    noktalamalar = ['.', ',', '!', '?', ':', ';']
    for isaret in noktalamalar:
        agirlik += metin.count(isaret) * 5
    return agirlik


def videoya_altyazi_ekle(hikaye_id, hikaye_metni, video_yolu):
    """Metni kelime gruplarına bölerek modern ve senkronize altyazı ekler."""
    print("🎬 Dinamik Altyazı entegrasyonu başlıyor (Lütfen bekleyin)...")

    dosya_dizini = os.path.dirname(video_yolu)
    yeni_dosya_adi = os.path.join(dosya_dizini, f"hikaye_{hikaye_id}_altyazili_video.mp4")

    try:
        ana_video = VideoFileClip(video_yolu)
        video_suresi = ana_video.duration
        genislik, yukseklik = ana_video.size

        tum_kelimeler = hikaye_metni.replace('\n', ' ').split()
        parcalar = []
        grup_boyutu = 6  # Senin yapına sadık kalarak 6 kelimede bıraktım

        for i in range(0, len(tum_kelimeler), grup_boyutu):
            grup = " ".join(tum_kelimeler[i:i + grup_boyutu])
            parcalar.append(grup)

        # ESKİ KOD: toplam_karakter = sum(len(p) for p in parcalar)
        # YENİ KOD: Sadece harfleri değil, virgül ve nokta boşluklarını da hesaba kat
        toplam_agirlik = sum(parca_agirligi_hesapla(p) for p in parcalar)

        klipler = [ana_video]
        zaman_sayaci = 0.0

        for parca in parcalar:
            # Süre artık düz karakter sayısına göre değil, ağırlıklı formüle göre hesaplanıyor
            parca_suresi = (parca_agirligi_hesapla(parca) / toplam_agirlik) * video_suresi

            altyazi = altyazi_klibi_olustur(parca, genislik, yukseklik, parca_suresi)
            altyazi = altyazi.set_start(zaman_sayaci)
            klipler.append(altyazi)

            zaman_sayaci += parca_suresi

        final_video = CompositeVideoClip(klipler)

        final_video.write_videofile(
            yeni_dosya_adi,
            fps=24,
            codec="libx264",
            audio_codec="aac",
            logger=None
        )

        ana_video.close()
        final_video.close()

        print(f"\n✅ BAŞARILI: Kayma düzeltilmiş altyazılı video oluşturuldu -> {yeni_dosya_adi}")
        return yeni_dosya_adi

    except Exception as e:
        print("❌ Altyazı ekleme hatası:", e)
        return None


def veritabanini_guncelle(hikaye_id, yeni_video_yolu):
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()

        sql_sorgu = "UPDATE Hikayeler SET VideoYolu = ? WHERE ID = ?"
        cursor.execute(sql_sorgu, (yeni_video_yolu, hikaye_id))
        conn.commit()
        conn.close()

        print("🎉 BAŞARILI: Veritabanı altyazılı video ile güncellendi! (Story 7 Tamamlandı)")
    except Exception as e:
        print("❌ Veritabanı güncelleme hatası:", e)


def ana_surec():
    print("--- 📝 Çevik Altyazı Yönetmeni (Hassas Senkron) ---\n")

    h_id, h_metin, v_yolu = son_hikaye_verilerini_getir()

    if h_id and h_metin and v_yolu:
        yeni_yol = videoya_altyazi_ekle(h_id, h_metin, v_yolu)
        if yeni_yol:
            veritabanini_guncelle(h_id, yeni_yol)
    else:
        print("❌ Gerekli dosyalar bulunamadı.")


if __name__ == "__main__":
    ana_surec()