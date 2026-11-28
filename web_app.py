import streamlit as st
import json
import os
from datetime import datetime

NAMA_FILE = "data_laporan.json"
FOLDER_FOTO = "folder_foto"
PASSWORD_ADMIN = "admin123"

if not os.path.exists(FOLDER_FOTO):
    os.makedirs(FOLDER_FOTO)

def muat_data():
    if os.path.exists(NAMA_FILE):
        with open(NAMA_FILE, "r") as file:
            return json.load(file)
    return []

def simpan_data(data):
    with open(NAMA_FILE, "w") as file:
        json.dump(data, file, indent=4)

with st.sidebar:
    st.header("Akses Pihak Sekolah")
    input_pass = st.text_input("Masukkan Password Admin:", type="password")
    
    if input_pass == PASSWORD_ADMIN:
        st.success("Mode Admin Aktif")
        is_admin = True
    elif input_pass != "":
        st.error("Password Salah!")
        is_admin = False
    else:
        st.info("Siswa tidak perlu login untuk melapor.")
        is_admin = False

st.title("SnapReport Sekolah")
st.write("Laporkan kerusakan fasilitas sekolah dilengkapi dengan bukti foto secara cepat.")

tab1, tab2 = st.tabs(["Buat Laporan", "Daftar Laporan"])

with tab1:
    st.subheader("Form Laporan Kerusakan Baru")
    with st.form("form_laporan", clear_on_submit=True):
        lokasi = st.text_input("Lokasi Kerusakan", placeholder="Contoh: Jalanan menuju parkiran (min. 5 huruf)")
        keterangan = st.text_area("Keterangan Kerusakan", placeholder="Contoh: Jalanan berlubang parah dan membahayakan (min. 10 huruf)")
        foto = st.file_uploader("Upload Foto Kerusakan (Wajib)", type=["jpg", "jpeg", "png"])
        
        tombol_kirim = st.form_submit_button("Kirim Laporan")

        if tombol_kirim:
            lokasi_bersih = lokasi.strip()
            keterangan_bersih = keterangan.strip()
            
            if len(lokasi_bersih) < 5 or len(keterangan_bersih) < 10:
                st.error("Gagal: Lokasi minimal 5 huruf dan keterangan minimal 10 huruf agar jelas!")
            elif lokasi_bersih.isdigit():
                st.error("Gagal: Nama lokasi tidak valid (tidak boleh hanya angka)!")
            elif foto is None:
                st.error("Gagal: Harap wajib melampirkan foto bukti kerusakan!")
            else:
                waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
                nama_file_foto = f"{waktu}_{foto.name}"
                path_foto = os.path.join(FOLDER_FOTO, nama_file_foto)
                
                with open(path_foto, "wb") as f:
                    f.write(foto.getbuffer())

                daftar_laporan = muat_data()
                laporan_baru = {
                    "lokasi": lokasi_bersih,
                    "keterangan": keterangan_bersih,
                    "status": "Sedang menunggu perbaikan",
                    "foto": path_foto
                }
                daftar_laporan.append(laporan_baru)
                simpan_data(daftar_laporan)

                st.success(f"Terima kasih! Laporan kerusakan di '{lokasi_bersih}' berhasil disimpan!")

with tab2:
    st.subheader("Daftar Laporan Masuk")
    daftar_laporan = muat_data()
    
    if len(daftar_laporan) == 0:
        st.info("Belum ada laporan kerusakan yang masuk.")
    else:
        opsi_status = ["Sedang menunggu perbaikan", "Dalam Proses Perbaikan", "Selesai Diperbaiki"]
        
        for indeks, laporan in enumerate(daftar_laporan):
            with st.container(border=True):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"### Laporan #{indeks + 1} — {laporan['lokasi']}")
                    st.write(f"**Keterangan:** {laporan['keterangan']}")
                    status_saat_ini = laporan.get("status", "Sedang menunggu perbaikan")
                    
                    if is_admin:
                        indeks_status = opsi_status.index(status_saat_ini) if status_saat_ini in opsi_status else 0
                        status_baru = st.selectbox(
                            "Ubah Status Perbaikan (Admin):",
                            opsi_status,
                            index=indeks_status,
                            key=f"status_{indeks}"
                        )
                        
                        if status_baru != status_saat_ini:
                            daftar_laporan[indeks]["status"] = status_baru
                            simpan_data(daftar_laporan)
                            st.rerun()

                        if st.button("Hapus Laporan Ini", key=f"hapus_{indeks}", type="secondary"):
                            foto_lama = laporan.get("foto")
                            if foto_lama and os.path.exists(foto_lama):
                                os.remove(foto_lama)

                            daftar_laporan.pop(indeks)
                            simpan_data(daftar_laporan)
                            st.rerun()
                    else:
                        st.info(f"**Status:** {status_saat_ini}")

                with col2:
                    alamat_foto = laporan.get("foto")
                    if alamat_foto and os.path.exists(alamat_foto):
                        st.image(alamat_foto, use_container_width=True)
                    else:
                        st.caption("*(Tidak ada lampiran foto)*")