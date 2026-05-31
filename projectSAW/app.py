import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from olahdata_hr import load_data_hr, hitung_saw

st.set_page_config(page_title="HR SUPPORT", layout="wide")

# Load Dataset
df = load_data_hr('Cost_of_Living_Index_by_Country_2024.csv')
kriteria_list = ['Cost of Living Index', 'Rental Cost Index', 'Groceries Index', 'Restaurant Price Index', 'Local Purchasing Power Index']

# Sidebar Navigation
st.sidebar.title("HR Decision Support")
page = st.sidebar.radio("Navigasi", ["Home", "Penentuan Bobot", "Rekomendasi Penempatan"])

if page == "Home":
    # Hero Section Overlay
    img_url = "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?q=80&w=1200&auto=format&fit=crop"
    st.markdown(f"""
        <div style="position: relative; width: 100%; height: 350px; border-radius: 15px; 
                    background-image: linear-gradient(rgba(0,0,0,0.6), rgba(0,0,0,0.6)), url('{img_url}');
                    background-size: cover; background-position: center; display: flex; 
                    align-items: center; justify-content: center; color: white; text-align: center;">
            <div>
                <h1 style="margin:0;">HR Decision Support</h1>
                <p style="font-size: 20px;">Sistem Optimasi Penempatan Kerja Luar Negeri dengan Metode SAW</p>
            </div>
        </div><br>
    """, unsafe_allow_html=True)

    # Kolom Deskriptif
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("### Cost Control")
        st.info("Menganalisis indeks sewa dan biaya hidup untuk menghemat budget tunjangan perusahaan.")
    with c2:
        st.markdown("### Fair Weighting")
        st.info("Menggunakan metode SAW untuk memberikan penilaian objektif antar berbagai negara.")
    with c3:
        st.markdown("### Employee Joy")
        st.info("Mempertimbangkan daya beli lokal agar karyawan tetap sejahtera di lokasi baru.")
elif page == "Penentuan Bobot":
    st.header("Konfigurasi Bobot Kriteria")
    st.markdown("""
        <style>
            /* Mengurangi gap antar widget di kolom */
            [data-testid="stVerticalBlock"] > div {
                gap: 0.5rem !important;
                padding-bottom: 0px !important;
            }
            /* Khusus buat mepetin teks total ke slider */
            .stSlider {
                margin-bottom: 15px !important;
            }
        </style>
    """, unsafe_allow_html=True)

    with st.container():
        st.write("Tentukan prioritas kepentingan (Total harus 100%):")
        
        col1, col2 = st.columns(2)
        with col1:
            w_col = st.number_input("Cost of Living Index", 0, 100, 20)
            w_rent = st.number_input("Rental Cost Index", 0, 100, 30)
            w_groc = st.number_input("Groceries Index", 0, 100, 10)
        with col2:
            w_rest = st.number_input("Restaurant Index", 0, 100, 10)
            w_pp = st.number_input("Purchasing Power", 0, 100, 30)

        total = w_col + w_rent + w_groc + w_rest + w_pp
        
        st.markdown(f"### **Total Bobot: {total}%**")
        
        if total == 100:
            st.session_state['weights'] = [w_col/100, w_rent/100, w_groc/100, w_rest/100, w_pp/100]
            st.success("Bobot Pas! Silakan lanjut ke Rekomendasi.")
        elif total <= 100:
            st.error(f"Bobot Kurang {abs(100-total)}%. Harus pas 100%!")
        elif total >= 100:
            st.error(f"Bobot Lebih {abs(100-total)}%. Harus pas 100%!")
    total = w_col + w_rent + w_groc + w_rest + w_pp
        
elif page == "Rekomendasi Penempatan":
    def table_style():
        return """
            <style>
            /* Meratakan teks di header tabel */
                th {
                    text-align: center !important;
                    background-color: #45b6fe !important;
                    color: white !important;
                    vertical-align: middle !important
                }
            /* Meratakan teks di sel tabel */
                td {
                    text-align: center !important;
                }
            /* Membuat tabel memenuhi lebar layar */
                .stTable {
                    width: 100%;
                }
            </style>
        """
    st.header("Analisis & Perbandingan Negara")

    # Kontrol Dinamis
    all_indices = [col for col in df.columns if 'Index' in col]
    selected_criteria = st.multiselect(
        "Pilih Kriteria Analisis:",
        options=all_indices,
        default=['Cost of Living Index', 'Rental Cost Index', 'Local Purchasing Power Index']
    )
    mode = st.radio("Mode Perbandingan:", ["Top Alternatif (Peringkat)", "Pilih Negara Spesifik"])

    if mode == "Top Alternatif (Peringkat)":
        num_show = st.number_input("Tampilkan berapa negara teratas?", 1, len(df), 5)
        df_to_analyze = df.copy()
    else:
        selected_countries = st.multiselect(
            "Pilih Negara yang ingin dibandingkan:",
            options=df['Country'].unique(),
            default=df['Country'].head(5).tolist() # Default 5 negara pertama
        )
        # Filter data hanya untuk negara yang dipilih user
        df_to_analyze = df[df['Country'].isin(selected_countries)].copy()
        num_show = len(selected_countries)

    if not selected_criteria or df_to_analyze.empty:
        st.error("Silakan pilih kriteria dan minimal satu negara!")
    else:
        # Input bobot
        st.subheader("Atur Bobot Kepentingan (%)")
        cols = st.columns(len(selected_criteria))
        dynamic_weights = []
        for i, criteria in enumerate(selected_criteria):
            with cols[i]:
                w = st.number_input(f"Bobot  Kriteria  {criteria}", 0, 100, 100//len(selected_criteria), key=f"w_{criteria}")
                dynamic_weights.append(w / 100)

        if round(sum(dynamic_weights), 2) == 1.0:
            # Hitung SAW hanya pada data yang difilter 
            df_final, matrix_r = hitung_saw(df_to_analyze, dynamic_weights, selected_criteria)
            df_final = df_final.sort_values(by='Score', ascending=False)

            # Output
            tab1, tab2 = st.tabs(["Perbandingan Statistik", "Grafik Perbandingan"])
            
            with tab1:
                st.markdown(table_style(), unsafe_allow_html=True) 
                
                st.success(f"Menampilkan {len(df_final.head(num_show))} Alternatif Terbaik")
                
                # Menyiapkan DataFrame untuk tampilan
                df_display = df_final.head(num_show).copy()
                df_display.insert(0, 'Ranking', range(1, len(df_display) + 1))
                
                rename_map = {col: f"{col} (Index)" for col in selected_criteria}
                rename_map['Score'] = 'Final Score'
                df_display = df_display.rename(columns=rename_map)
                cols_to_show = ['Ranking', 'Country', 'Final Score'] + [f"{col} (Index)" for col in selected_criteria]
                
                st.table(df_display[cols_to_show])
                
            with tab2:
                top_n = df_final.head(num_show)
                fig, ax = plt.subplots(figsize=(10, 6))
                bars = ax.barh(top_n['Country'], top_n['Score'], color='#45b6fe')

                ax.bar_label(bars, fmt='%.3f', padding=3)
                
                ax.set_xlabel('Skor Preferensi (0 - 1)')
                ax.set_title(f'Peringkat Negara Berdasarkan {len(selected_criteria)} Kriteria')
                plt.gca().invert_yaxis()
                st.pyplot(fig)
                
        else:
            total_w = sum(dynamic_weights)
            st.warning(f"Total bobot harus 100%! **Total Bobot: {total_w*100:.0f}%**")
