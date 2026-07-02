import os
import subprocess
import sys


def baslik_yazdir():
    """Terminal ekranını temizler ve şık bir başlık atar."""
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=" * 65)
    print("      🚀 ÇEVİK HİKAYE & VİDEO MOTORU (SUNUM KONTROLÜ) 🚀")
    print("=" * 65)


def menu_goster():
    print("\nLütfen test etmek istediğiniz modülü seçin:")
    print("  1. 📝 Yeni Hikaye Üret (main.py)")
    print("  2. 🖼️ Son Hikaye İçin Görselleri İndir (story3_gorsel.py)")
    print("  3. 🔊 Son Hikaye İçin Ses Üret (story4_ses.py)")
    print("  4. 🎬 Final Videosunu Montajla [DÜZ KESİM] (story5_video.py)")
    print("  5. 🌟 Final Videosunu Montajla [SİNEMATİK GEÇİŞLİ] (story6_editliVideo.py)")
    print("-" * 65)
    print("  6. ✨ OTOMATİK MOD [DÜZ] (Hikayeden -> Düz Videoya)")
    print("  7. 🌟 OTOMATİK MOD [SİNEMATİK] (Hikayeden -> Geçişli Videoya)")
    print("  0. ❌ Çıkış")
    print("-" * 65)


def script_calistir(script_adi):
    """Verilen Python dosyasını, doğru sanal ortam (venv) ile tetikler."""
    print(f"\n>>> [{script_adi}] BAŞLATILIYOR...\n")
    try:
        # sys.executable, PyCharm'ın o an kullandığı doğru Python yolunu otomatik bulur
        subprocess.run([sys.executable, script_adi], check=True)
    except Exception as e:
        print(f"\n❌ {script_adi} çalışırken bir hata oluştu.")
        print(f"Hata Detayı: {e}")


def ana_program():
    while True:
        baslik_yazdir()
        menu_goster()
        secim = input("👉 Seçiminiz (0-7): ")

        if secim == '1':
            script_calistir("main.py")
            input("\nMenüye dönmek için Enter'a basın...")

        elif secim == '2':
            script_calistir("story3_gorsel.py")
            input("\nMenüye dönmek için Enter'a basın...")

        elif secim == '3':
            script_calistir("story4_ses.py")
            input("\nMenüye dönmek için Enter'a basın...")

        elif secim == '4':
            script_calistir("story5_video.py")
            input("\nMenüye dönmek için Enter'a basın...")

        elif secim == '5':
            script_calistir("story6_editliVideo.py")
            input("\nMenüye dönmek için Enter'a basın...")

        elif secim == '6':
            print("\n🚀 OTOMATİK BORU HATTI (DÜZ MONTAJ) BAŞLATILIYOR 🚀")
            script_calistir("main.py")
            script_calistir("story3_gorsel.py")
            script_calistir("story4_ses.py")
            script_calistir("story5_video.py")
            print("\n🎉 İŞLEM TAMAM: Düz montajlı video hazır!")
            input("\nMenüye dönmek için Enter'a basın...")

        elif secim == '7':
            print("\n🌟 OTOMATİK BORU HATTI (SİNEMATİK MONTAJ) BAŞLATILIYOR 🌟")
            script_calistir("main.py")
            script_calistir("story3_gorsel.py")
            script_calistir("story4_ses.py")
            script_calistir("story6_editliVideo.py")
            print("\n🎉 İŞLEM TAMAM: Sinematik geçişli video hazır!")
            input("\nMenüye dönmek için Enter'a basın...")

        elif secim == '0':
            print("\n👋 Çıkış yapılıyor. Sunumda başarılar dilerim!")
            break

        else:
            print("\n❌ Geçersiz seçim, lütfen 0 ile 7 arasında bir tuşa basın.")
            input("\nDevam etmek için Enter'a basın...")


if __name__ == "__main__":
    ana_program()