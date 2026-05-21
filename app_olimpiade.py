import streamlit as st
import pandas as pd
import random
import os

# Mengubah nama tab di browser
st.set_page_config(page_title="Kuis Latihan Olimpiade", layout="centered")

@st.cache_data
def load_bank_soal():
    # Memastikan file Excel dibaca di folder yang sama
    file_name = "MASTER_Soal.xlsx"
    if not os.path.exists(file_name):
        st.error(f"File {file_name} tidak ditemukan! Pastikan file Excel berada di folder yang sama dengan script ini.")
        st.stop()
    return pd.read_excel(file_name).dropna(subset=['Soal'])

if 'bank_soal' not in st.session_state:
    st.session_state.bank_soal = load_bank_soal()

if 'soal_terpilih' not in st.session_state:
    soal_list = st.session_state.bank_soal.to_dict('records')
    # Mengambil 30 soal secara acak
    st.session_state.soal_terpilih = random.sample(soal_list, min(30, len(soal_list)))
    st.session_state.idx = 0
    st.session_state.skor = 0
    st.session_state.submitted = False

# Mengubah judul utama aplikasi
st.title("🩺 Kuis Latihan Olimpiade")
idx = st.session_state.idx

if idx < len(st.session_state.soal_terpilih):
    soal = st.session_state.soal_terpilih[idx]
    st.progress((idx) / len(st.session_state.soal_terpilih))
    
    # PERBAIKAN: Menggunakan kolom 'Topik' sesuai dengan isi file Excel asli
    kategori = soal.get('Topik', 'Umum')
    st.write(f"**Soal {idx + 1}** | Kategori: *{kategori}*")
    st.subheader(soal.get('Soal', ''))
    
    opsi_data = {
        "A": soal.get('Opsi A'), "B": soal.get('Opsi B'), 
        "C": soal.get('Opsi C'), "D": soal.get('Opsi D'), "E": soal.get('Opsi E')
    }
    opsi_valid = {k: v for k, v in opsi_data.items() if pd.notna(v) and str(v).strip() != ""}
    
    with st.form(key=f"form_{idx}"):
        pilihan = st.radio("Pilihan Jawaban:", options=list(opsi_valid.values()), index=None)
        submitted = st.form_submit_button("Cek Jawaban")
        
        if submitted:
            if pilihan is None:
                st.warning("Pilih jawaban dulu!")
            else:
                st.session_state.submitted = True
                benar_key = str(soal.get('Jawaban Benar', '')).strip()
                teks_benar = opsi_valid.get(benar_key)
                
                if pilihan == teks_benar:
                    st.success("✅ Benar!")
                    st.session_state.skor += 1
                else:
                    st.error(f"❌ Salah. Jawaban yang benar: {teks_benar}")
                
                pembahasan = soal.get('Pembahasan Klinis', 'Tidak ada pembahasan untuk soal ini.')
                st.info(f"**Pembahasan:** {pembahasan}")

    if st.session_state.submitted:
        if st.button("Lanjut Soal Berikutnya ➡️"):
            st.session_state.idx += 1
            st.session_state.submitted = False
            st.rerun()
else:
    st.balloons()
    st.success(f"Selesai! Skor Akhir: {st.session_state.skor} / {len(st.session_state.soal_terpilih)}")
    if st.button("Ulangi Kuis (Acak Soal Baru)"):
        st.session_state.clear()
        st.rerun()