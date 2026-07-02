import os
import pyodbc
import shutil

# Temizlenecek klasörlerin listesi
KLASORLER = [
    "uretilen_gorseller",
    "uretilen_sesler",
    "uretilen_videolar"
]

# Veritabanı bağlantı ayarı
CONN_STR = (
    r'DRIVER={ODBC Driver 17 for SQL Server};'
    r'SERVER=.\SQLEXPRESS;'
    r'DATABASE=CevikHikayeProjesi;'
    r'Trusted_Connection=yes;'
)


def klasorleri_temizle():
    """Belirtilen klasörlerin içindeki tüm dosyaları siler ve klasörleri sıfırlar."""
    print("🧹 Klasör temizliği başlıyor...")
    for klasor in KLASORLER:
        if os.path.exists(klasor):
            try:
                # Klasörü içindekilerle birlikte tamamen sil
                shutil.rmtree(klasor)
                # İçi boş, tertemiz bir şekilde yeniden oluştur
                os.makedirs(klasor)
                print(f"  ✅ '{klasor}' klasörü sıfırlandı.")
            except Exception as e:
                print(f"  ❌ '{klasor}' temizlenirken hata: {e}")
        else:
            # Klasör hiç yoksa sıfırdan oluştur
            os.makedirs(klasor)
            print(f"  ✅ '{klasor}' klasörü sıfırdan oluşturuldu.")


def veritabanini_sifirla():
    """Hikayeler tablosundaki tüm verileri siler ve ID sayacını 1'e eşitler."""
    print("\n🗄️ Veritabanı sıfırlama başlıyor...")
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()

        # TRUNCATE komutu hem tüm satırları siler hem de otomatik artan ID'yi 1'e döndürür
        cursor.execute("TRUNCATE TABLE Hikayeler")
        conn.commit()
        conn.close()

        print("  ✅ 'Hikayeler' tablosu tamamen temizlendi. Yeni kayıtlar ID: 1'den başlayacak.")
    except Exception as e:
        print(f"  ❌ Veritabanı sıfırlanırken hata oluştu: {e}")


def ana_surec():
    print("=" * 55)
    print("     ⚠️ SİSTEM SIFIRLAMA (FABRİKA AYARLARI) ⚠️")
    print("=" * 55)

    onay = input("Tüm veritabanı ve üretilen dosyalar silinecek. Onaylıyor musunuz? (E/H): ")

    if onay.lower() == 'e':
        klasorleri_temizle()
        veritabanini_sifirla()
        print("\n🎉 İŞLEM TAMAM: Sistem sıfırlandı! Artık yepyeni bir teste başlayabilirsiniz.")
    else:
        print("\n❌ İşlem iptal edildi. Hiçbir dosya veya veri silinmedi.")


if __name__ == "__main__":
    ana_surec()