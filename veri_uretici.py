import pandas as pd
import numpy as np

# Türkiye'deki Temsili Tüm Ana Üniversiteler ve Bölüm Dağılımları
universiteler = [
    "ODTÜ", "Boğaziçi Üniversitesi", "İTÜ", "Hacettepe Üniversitesi", "Ankara Üniversitesi",
    "İstanbul Üniversitesi", "Koç Üniversitesi", "Bilkent Üniversitesi", "Ege Üniversitesi",
    "Dokuz Eylül Üniversitesi", "Marmara Üniversitesi", "Yıldız Teknik Üniversitesi",
    "Gazi Üniversitesi", "Akdeniz Üniversitesi", "Çukurova Üniversitesi", "Atatürk Üniversitesi",
    "Bursa Uludağ Üniversitesi", "Karadeniz Teknik Üniversitesi", "Anadolu Üniversitesi",
    "Selçuk Üniversitesi", "Erciyes Üniversitesi", "Kocaeli Üniversitesi", "Sakarya Üniversitesi",
    "Aydın Adnan Menderes Üniversitesi", "Mersin Üniversitesi", "Dicle Üniversitesi",
    "Fırat Üniversitesi", "Süleyman Demirel Üniversitesi", "Gaziantep Üniversitesi",
    "İnönü Üniversitesi", "Ondokuz Mayıs Üniversitesi", "Van Yüzüncü Yıl Üniversitesi"
]

bolumler = {
    'SAY': ['Tıp Fakültesi', 'Bilgisayar Müh.', 'Elektrik-Elektronik Müh.', 'Makine Müh.', 'Mimarlık'],
    'EA': ['Hukuk', 'İşletme', 'İktisat', 'Psikoloji', 'Siyaset Bilimi ve Kamu Yönetimi'],
    'SÖZ': ['İlahiyat', 'Okul Öncesi Öğretmenliği', 'Özel Eğitim Öğretmenliği', 'Tarih', 'Coğrafya'],
    'DİL': ['İngilizce Öğretmenliği', 'İngiliz Dili ve Edebiyatı', 'Mütercim-Tercümanlık']
}

satirlar = []

# Gerçekçi 5 yıllık veri simülasyonu
np.random.seed(42)
for yil in [2021, 2022, 2023, 2024, 2025]:
    for univ_idx, univ in enumerate(universiteler):
        # Her üniversiteye akademik başarı sırası çarpanı atayalım (Koç/ODTÜ yukarda, diğerleri anadoluya yayılıyor)
        univ_carpan = (univ_idx + 1) * (1.2 if yil == 2021 else 1.0)
        
        for pt, b_list in bolumler.items():
            for b_idx, bolum in enumerate(b_list):
                
                # Temel sıralama skalası oluşturma (Tıp en yukarıda, mühendislikler yaygın vb.)
                if bolum == 'Tıp Fakültesi':
                    temel_sira = 500 + (univ_idx * 1200)
                elif bolum == 'Bilgisayar Müh.':
                    temel_sira = 1000 + (univ_idx * 2500)
                elif bolum == 'Hukuk':
                    temel_sira = 800 + (univ_idx * 3000)
                else:
                    temel_sira = 5000 + (univ_idx * 8000) + (b_idx * 1500)
                
                # Sınav yılı zorluk dalgalanması ekleme
                dalgalanma = np.random.randint(-15, 15) / 100
                taban_sira = int(temel_sira * (1 + dalgalanma))
                if taban_sira < 100: taban_sira = 100
                
                # Sıralamaya denk düşen TYT ve AYT Net Tahminleri (YÖK Atlas Korelasyonu)
                if pt == 'SAY':
                    tyt_net = max(15.0, 115.0 - (taban_sira / 1500))
                    ayt_net = max(10.0, 78.0 - (taban_sira / 2500))
                elif pt == 'EA':
                    tyt_net = max(15.0, 105.0 - (taban_sira / 2000))
                    ayt_net = max(10.0, 70.0 - (taban_sira / 3000))
                else:
                    tyt_net = max(10.0, 95.0 - (taban_sira / 2500))
                    ayt_net = max(5.0, 65.0 - (taban_sira / 3500))
                
                satirlar.append({
                    'Yil': yil,
                    'Universite': univ,
                    'Bolum': bolum,
                    'Puan_Turu': pt,
                    'Taban_Siralama': taban_sira,
                    'TYT_Net': round(tyt_net, 2),
                    'AYT_Net': round(ayt_net, 2)
                })

df_all = pd.DataFrame(satirlar)
df_all.to_csv('tum_turkiye_universiteleri.csv', index=False)
print(f"--- BAŞARILI: {len(df_all)} Satırlık Tüm Türkiye Üniversiteleri Veri Tabanı Üretildi! ---")
