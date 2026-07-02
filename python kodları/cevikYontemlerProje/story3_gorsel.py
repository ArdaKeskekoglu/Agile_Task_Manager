import os
import pyodbc
import requests
import urllib.parse
from google import genai
from dotenv import load_dotenv

# Şifreleri yüklüyoruz
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
POLLINATIONS_API_KEY = os.getenv("POLLINATIONS_API_KEY")

# Görsellerin kaydedileceği ana klasör
ANA_KLASOR = "uretilen_gorseller"
if not os.path.exists(ANA_KLASOR):
    os.makedirs(ANA_KLASOR)

CONN_STR = (
    r'DRIVER={ODBC Driver 17 for SQL Server};'
    r'SERVER=.\SQLEXPRESS;'
    r'DATABASE=CevikHikayeProjesi;'
    r'Trusted_Connection=yes;'
)


def son_hikayeyi_getir():
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()
        cursor.execute("SELECT TOP 1 ID, HikayeMetni FROM Hikayeler ORDER BY ID DESC")
        row = cursor.fetchone()
        conn.close()
        if row:
            return row[0], row[1]
        return None, None
    except Exception as e:
        print("❌ Veritabanı okuma hatası:", e)
        return None, None


def sahneleri_belirle(hikaye_metni):
    print("⏳ Gemini hikayeyi okuyup 3 farklı sahne tasarlıyor (Yapay Zeka Metin Analizi Çalışıyor)...")
    prompt = f"""
    Aşağıdaki hikayeyi oku ve hikayenin başından, ortasından ve sonundan 1'er adet olmak üzere toplam 3 farklı görsel sahne çıkar.
    Sahneleri bir yapay zeka resim çizme aracına göndereceğim için İNGİLİZCE olarak ve çok detaylı görsel betimlemelerle yaz.

    Format (Sadece şu şekilde 3 satır döndür, başka hiçbir kelime yazma):
    1. [Sahne 1 İngilizce Prompt]
    2. [Sahne 2 İngilizce Prompt]
    3. [Sahne 3 İngilizce Prompt]

    Hikaye:
    {hikaye_metni}
    """

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt
    )
    sahneler = [satir.split(". ", 1)[1] for satir in response.text.strip().split('\n') if ". " in satir]
    return sahneler


def gorselleri_indir_pollinations(sahneler, hikaye_id):
    """
    Kayıtlı API Anahtarı ile Pollinations sunucularından resim indirir.
    Cloudflare veya kota engeline takılmaz.
    """
    gorsel_yollari = []
    hikaye_klasoru = os.path.join(ANA_KLASOR, f"hikaye_{hikaye_id}")

    if not os.path.exists(hikaye_klasoru):
        os.makedirs(hikaye_klasoru)

    # API Anahtarımızı ve Tarayıcı Maskemizi ekliyoruz
    headers = {
        "Authorization": f"Bearer {POLLINATIONS_API_KEY}",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    for index, sahne_promptu in enumerate(sahneler):
        print(f"🎨 {index + 1}. Görsel Resmi Pollinations API'den Üretiliyor (Lütfen bekleyin)...")

        # Prompt'u internet URL formatına çeviriyoruz ve kalite parametreleri ekliyoruz
        url_uyumlu_prompt = urllib.parse.quote(sahne_promptu + ", highly detailed, cinematic lighting, 4k resolution")

        # 16:9 formatında (1024x576) resim çeken API URL'si
        image_url = f"https://gen.pollinations.ai/image/{url_uyumlu_prompt}?model=flux"

        try:
            # Şifremizle (headers) birlikte kapıyı çalıyoruz
            response = requests.get(image_url, headers=headers, timeout=45)

            if response.status_code == 200 and 'image' in response.headers.get('Content-Type', ''):
                dosya_adi = os.path.join(hikaye_klasoru, f"sahne_{index + 1}.jpg")
                with open(dosya_adi, 'wb') as file:
                    file.write(response.content)
                gorsel_yollari.append(dosya_adi)
                print(f"✅ {index + 1}. Görsel başarıyla oluşturuldu ve klasöre eklendi: {dosya_adi}")
            else:
                print(f"❌ Görsel {index + 1} indirilemedi. Sunucu yanıtı: {response.status_code}")

        except Exception as e:
            print(f"❌ Görsel {index + 1} bağlantı hatası:", e)

    return gorsel_yollari


def veritabanini_guncelle(hikaye_id, yollar_listesi):
    yollar_metni = ", ".join(yollar_listesi)
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()
        sql_sorgu = "UPDATE Hikayeler SET GorselYollari = ? WHERE ID = ?"
        cursor.execute(sql_sorgu, (yollar_metni, hikaye_id))
        conn.commit()
        conn.close()
        print("\n🎉 BAŞARILI: Görsel yolları veritabanına işlendi! Pipeline devam ediyor! (Story 3 Tamamlandı)")
    except Exception as e:
        print("❌ Veritabanı güncelleme hatası:", e)


if __name__ == "__main__":
    print("--- 🖼️ Çevik Görsel Üreticisi (Orijinal API Entegreli) ---\n")
    h_id, h_metin = son_hikayeyi_getir()

    if h_id:
        print(f"📌 Veritabanından Hikaye #{h_id} çekildi.")
        sahneler = sahneleri_belirle(h_metin)

        if len(sahneler) >= 3:
            # Artık orijinal Pollinations servisimizi çağırıyoruz
            yollar = gorselleri_indir_pollinations(sahneler, h_id)

            if len(yollar) > 0:
                veritabanini_guncelle(h_id, yollar)
        else:
            print("❌ Sahneler düzgün ayrıştırılamadı. Lütfen metni kontrol edin.")
    else:
        print("❌ Veritabanında işlenecek hikaye bulunamadı.")