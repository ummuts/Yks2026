import streamlit as st
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import matplotlib.pyplot as plt
import os
import io

st.set_page_config(page_title="YKS Gelişmiş Analiz ve Tercih Motoru", layout="wide")

# 1. Veri Yükleme
@st.cache_data
def veri_yukle():
    dosya_yolu = "tum_turkiye_universiteleri.csv"
    if os.path.exists(dosya_yolu):
        return pd.read_csv(dosya_yolu)
    else:
        st.error(f"Hata: '{dosya_yolu}' dosyası bulunamadı!")
        return pd.DataFrame()

df = veri_yukle()

if not df.empty:
    # Model Eğitimi
    X = df[['TYT_Net', 'AYT_Net']].values
    y = df['Taban_Siralama'].values
    model = RandomForestRegressor(n_estimators=50, random_state=42, n_jobs=-1)
    model.fit(X, y)

    def net_hesapla(d, y):
        return max(0.0, float(d) - (float(y) * 0.25))

    # --- ARAYÜZ ---
    st.title("🎯 YKS Gelişmiş Analiz ve Tercih Motoru")
    st.write("Verilerinizi analiz edin, grafiksel değişimi görün ve tercih listenizi indirin.")

    # Sol Giriş Paneli
    st.sidebar.header("📋 Net Giriş Paneli")
    puan_turu = st.sidebar.selectbox("Puan Türü", ["SAY", "EA", "SÖZ", "DİL"])
    
    st.sidebar.subheader("✏️ TYT Doğru/Yanlış")
    tyt_d = st.sidebar.number_input("TYT Doğru", min_value=0, max_value=120, value=98)
    tyt_y = st.sidebar.number_input("TYT Yanlış", min_value=0, max_value=120, value=8)
    
    st.sidebar.subheader("📐 AYT Doğru/Yanlış")
    ayt_d = st.sidebar.number_input("AYT Doğru", min_value=0, max_value=80, value=68)
    ayt_y = st.sidebar.number_input("AYT Yanlış", min_value=0, max_value=80, value=4)

    # Ana Sayfa Filtreleri
    st.subheader("🔍 Filtreleme ve Grafik Seçimi")
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        kullanilabilir_bolumler = sorted(df[df['Puan_Turu'] == puan_turu]['Bolum'].unique())
        secilen_bolum = st.selectbox("🎯 Bölüm Seçin", kullanilabilir_bolumler)
    with col_f2:
        kullanilabilir_univler = sorted(df[(df['Puan_Turu'] == puan_turu) & (df['Bolum'] == secilen_bolum)]['Universite'].unique())
        grafik_univ = st.selectbox("📈 5 Yıllık Trendini Grafik Görmek İstediğiniz Üniversite", kullanilabilir_univler)

    st.write("---")

    # Hesapla Butonu
    if st.sidebar.button("Analiz Raporunu Oluştur"):
        tyt_net = net_hesapla(tyt_d, tyt_y)
        ayt_net = net_hesapla(ayt_d, ayt_y)
        tahmini_siralama = int(model.predict(np.array([[tyt_net, ayt_net]]))[0])
        
        # Skor Kartları
        c1, c2, c3 = st.columns(3)
        c1.metric("Toplam TYT Net", f"{tyt_net:.2f}")
        c2.metric("Toplam AYT Net", f"{ayt_net:.2f}")
        c3.metric("Tahmini Başarı Sıralamanız", f"~ {tahmini_siralama:,}")

        # --- SEKMELİ GÖRÜNÜM (Tab) ---
        tab1, tab2 = st.tabs(["📋 Tüm Türkiye Tercih Listesi", "📈 5 Yıllık Grafiksel Analiz"])
        
        with tab1:
            filtreli_df = df[(df['Puan_Turu'] == puan_turu) & (df['Bolum'] == secilen_bolum)].copy()
            sonuclar = []
            gruplar = filtreli_df.groupby('Universite')
            
            for univ_adi, grup in gruplar:
                min_sira = int(grup['Taban_Siralama'].min())
                max_sira = int(grup['Taban_Siralama'].max())
                
                if tahmini_siralama <= min_sira:
                    ihtimal = "🟢 %90+ (İhtimal Çok Yüksek)"
                elif tahmini_siralama <= (min_sira + max_sira) / 2:
                    ihtimal = "🟡 %60 - %90 (Şansı Yüksek)"
                elif tahmini_siralama <= max_sira:
                    ihtimal = "🟠 %30 - %60 (Sınırda / Riskli)"
                else:
                    ihtimal = "🔴 %10- (İhtimal Düşük)"
                    
                sonuclar.append({
                    'Üniversite': univ_adi,
                    'Bölüm': secilen_bolum,
                    'En İyi Taban Sıralama': min_sira,
                    'En Kötü Taban Sıralama': max_sira,
                    'Kazanma Durumu': ihtimal
                })
                
            if sonuclar:
                sonuc_df = pd.DataFrame(sonuclar).sort_values(by='En İyi Taban Sıralama')
                
                # --- EXCEL ÇIKTI MODÜLÜ ---
                buffer = io.BytesIO()
                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                    sonuc_df.to_excel(writer, index=False, sheet_name='Tercih Raporu')
                
                st.download_button(
                    label="📥 Tercih Listenizi Excel Olarak İndirin",
                    data=buffer.getvalue(),
                    file_name=f"YKS_Tercih_Raporu_{secilen_bolum}.xlsx",
                    mime="application/vnd.ms-excel"
                )
                
                # Ekran Gösterimi Formatlaması
                gosterim_df = sonuc_df.copy()
                gosterim_df['En İyi Taban Sıralama'] = gosterim_df['En İyi Taban Sıralama'].apply(lambda x: f"{x:,}")
                gosterim_df['En Kötü Taban Sıralama'] = gosterim_df['En Kötü Taban Sıralama'].apply(lambda x: f"{x:,}")
                st.dataframe(gosterim_df, use_container_width=True)
                
        with tab2:
            st.subheader(f"📊 {grafik_univ} - {secilen_bolum} Başarı Sırası Trendi")
            
            # Seçilen üniversitenin 5 yıllık verilerini çekip yıla göre sıralıyoruz
            grafik_data = df[(df['Universite'] == grafik_univ) & (df['Bolum'] == secilen_bolum)].sort_values(by='Yil')
            
            if not grafik_data.empty:
                fig, ax = plt.subplots(figsize=(10, 4))
                
                # Çizgi Grafiği Çizimi
                ax.plot(grafik_data['Yil'].astype(str), grafik_data['Taban_Siralama'], marker='o', color='#1E88E5', linewidth=2.5, label="Taban Sıralama")
                
                # Adayın kendi tahmini sıralamasını grafiğe yatay kırmızı çizgi olarak ekliyoruz
                ax.axhline(y=tahmini_siralama, color='red', linestyle='--', linewidth=1.5, label=f"Sizin Sıralamanız (~{tahmini_siralama:,})")
                
                ax.set_xlabel("Sınav Yılı", fontsize=10)
                ax.set_ylabel("Taban Başarı Sıralaması", fontsize=10)
                ax.grid(True, linestyle=':', alpha=0.6)
                ax.legend(loc="upper right")
                
                # Grafik YKS sıralaması içerdiği için y eksenini ters çeviriyoruz (Kanalda yukarı çıktıkça derece artar)
                ax.invert_yaxis()
                
                st.pyplot(fig)
                st.caption("Not: YKS sıralama grafiklerinde eksenin yukarıda olması, bölümün daha yüksek başarı sırasıyla kapattığını (zorlaştığını) gösterir.")
            else:
                st.info("Grafik çizimi için veri bulunamadı.")
