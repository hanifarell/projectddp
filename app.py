from pathlib import Path
import html
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Pengelolaan Keuangan & Anggaran Harian Kos",
    layout="wide",
)

base_dir = Path(__file__).parent
css_path = base_dir / "style.css"
css_content = css_path.read_text(encoding="utf-8") if css_path.exists() else ""

# 1. Inisialisasi data di session state 
if "penghuni" not in st.session_state:
    st.session_state.penghuni = [
        {"Kamar": "A01", "Nama": "Budi", "Sewa": 2500000, "Status": "Lunas"},
        {"Kamar": "A02", "Nama": "Rina", "Sewa": 2500000, "Status": "Lunas"},
        {"Kamar": "A04", "Nama": "Salsa", "Sewa": 1500000, "Status": "Menunggak"},
    ]

if "pengeluaran" not in st.session_state:
    st.session_state.pengeluaran = [
        {"Tanggal": "2026-12-01", "Kategori": "Operasional", "Keterangan": "Listrik & Air", "Nominal": 1500000},
        {"Tanggal": "2026-12-03", "Kategori": "Harian", "Keterangan": "Kebersihan & galon", "Nominal": 650000},
    ]

if "anggaran_harian" not in st.session_state:
    st.session_state.anggaran_harian = 3500000

if "tiket_keluhan" not in st.session_state:
    st.session_state.tiket_keluhan = [
        {
            "Kamar": "B02",
            "Laporan": "Kran wastafel menetes terus",
            "Tanggal Masuk": "02 Des 2026",
            "Status": "Diproses",
        }
    ]

if "keamanan" not in st.session_state:
    st.session_state.keamanan = [
        {
            "Waktu": "02 Des 2026, 21:30",
            "Catatan Keamanan / Tamu": "Gerbang utama dikunci; tamu kamar A01 melapor",
            "Status": "Tercatat",
        }
    ]


def format_rp(angka: int) -> str:
    return f"Rp {angka:,.0f}".replace(",", ".")


# 2. Navigasi Sidebar

menu = [
    "1. Ringkasan & Kas Bulanan",
    "2. Sewa & Data Penghuni",
    "3. Anggaran & Pengeluaran Harian",
    "4. Keluhan & Keamanan",
]
pilihan = st.sidebar.radio("Pilih Halaman Beranda:", menu)

# Hitung ringkasan bersama
pemasukan_sewa = sum(p["Sewa"] for p in st.session_state.penghuni if p["Status"] == "Lunas")
total_pengeluaran = sum(x["Nominal"] for x in st.session_state.pengeluaran)
sisa_anggaran = st.session_state.anggaran_harian - total_pengeluaran
kamar_menunggak = [p for p in st.session_state.penghuni if p["Status"] == "Menunggak"]
keluhan_aktif = [k for k in st.session_state.tiket_keluhan if k["Status"] != "Selesai"]

# 3. Halaman 1: Ringkasan & Kas Harian

if pilihan == "1. Ringkasan & Kas Bulanan":
    alert_rows = []
    for p in kamar_menunggak:
        alert_rows.append(
            f"<tr>"
            f"<td>Tunggakan Sewa</td>"
            f"<td>Kamar {html.escape(p['Kamar'])} ({html.escape(p['Nama'])}) - Pembayaran belum lunas</td>"
            f"<td><span class='badge badge-danger'>Menunggak</span></td>"
            f"</tr>"
        )

    for k in keluhan_aktif:
        badge_cls = "badge-warn" if k["Status"] == "Diproses" else "badge-danger"
        alert_rows.append(
            f"<tr>"
            f"<td>Keluhan Fasilitas</td>"
            f"<td>Kamar {html.escape(k['Kamar'])} - {html.escape(k['Laporan'])}</td>"
            f"<td><span class='badge {badge_cls}'>{html.escape(k['Status'])}</span></td>"
            f"</tr>"
        )

    if not alert_rows:
        alert_rows.append("<tr><td colspan='3'>Tidak ada alert prioritas saat ini.</td></tr>")

    ringkasan_html = f"""
    <!DOCTYPE html>
    <html lang="id">
    <head>
      <meta charset="UTF-8" />
      <style>{css_content}\n.topbar, .nav-4-halaman {{ display: none; }}</style>
    </head>
    <body>
      <main class="container">
        <div class="grid-kpi">
          <div class="card">
            <div>Pemasukan Sewa Bulan Ini</div>
            <div class="kpi-value">{format_rp(pemasukan_sewa)}</div>
          </div>
          <div class="card">
            <div>Pengeluaran Harian &amp; Operasional</div>
            <div class="kpi-value">{format_rp(total_pengeluaran)}</div>
          </div>
          <div class="card">
            <div>Sisa Anggaran Harian</div>
            <div class="kpi-value">{format_rp(sisa_anggaran)}</div>
          </div>
          <div class="card">
            <div>Kamar Menunggak</div>
            <div class="kpi-value">{len(kamar_menunggak)} Kamar</div>
          </div>
        </div>

        <div class="card">
          <h2>Data Penghuni Kost</h2>
          <table>
            <thead>
              <tr>
                <th>Jenis</th>
                <th>Keterangan</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {"".join(alert_rows)}
            </tbody>
          </table>
        </div>
      </main>
    </body>
    </html>
    """
    components.html(ringkasan_html, height=700, scrolling=True)

# Halaman 2: Sewa & Data Penghuni 

elif pilihan == "2. Sewa & Data Penghuni":
    st.header("Sewa & Data Penghuni")
    with st.form("form_penghuni", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns(4)
        kamar = c1.text_input("No. Kamar", placeholder="A05")
        nama = c2.text_input("Nama Penghuni", placeholder="Andi")
        sewa = c3.number_input("Tarif Sewa (Rp)", min_value=0, step=50000, value=1500000)
        status = c4.selectbox("Status", ["Lunas", "Menunggak"])
        if st.form_submit_button("Simpan Penghuni") and kamar.strip() and nama.strip():
            st.session_state.penghuni.append({
                "Kamar": kamar.strip(),
                "Nama": nama.strip(),
                "Sewa": int(sewa),
                "Status": status,
            })
            st.success("Data penghuni tersimpan.")
            st.rerun()

    edited_penghuni = st.data_editor(
        pd.DataFrame(st.session_state.penghuni),
        num_rows="dynamic",
        use_container_width=True,
        key="editor_penghuni",
    )
    st.session_state.penghuni = edited_penghuni.to_dict("records")

# 5. Halaman 3: Anggaran & Pengeluaran Harian

elif pilihan == "3. Anggaran & Pengeluaran Harian":
    st.header("Anggaran & Pengeluaran Harian")
    st.session_state.anggaran_harian = st.number_input(
        "Batas Anggaran (Rp)",
        min_value=0,
        step=100000,
        value=int(st.session_state.anggaran_harian),
    )

    with st.form("form_pengeluaran", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns(4)
        tanggal = c1.date_input("Tanggal")
        kategori = c2.selectbox("Kategori", ["Harian", "Operasional", "Perbaikan", "Lainnya"])
        keterangan = c3.text_input("Keterangan", placeholder="Contoh: Beli sapu")
        nominal = c4.number_input("Nominal (Rp)", min_value=0, step=10000, value=25000)
        if st.form_submit_button("Simpan Pengeluaran") and nominal > 0:
            st.session_state.pengeluaran.append({
                "Tanggal": str(tanggal),
                "Kategori": kategori,
                "Keterangan": keterangan.strip() or "-",
                "Nominal": int(nominal),
            })
            st.success("Pengeluaran tersimpan.")
            st.rerun()

    edited_pengeluaran = st.data_editor(
        pd.DataFrame(st.session_state.pengeluaran),
        num_rows="dynamic",
        use_container_width=True,
        key="editor_pengeluaran",
    )
    st.session_state.pengeluaran = edited_pengeluaran.to_dict("records")

# --- 6. Halaman 4: Keluhan & Log Keamanan ---
elif pilihan == "4. Keluhan & Keamanan":
    st.header("Keluhan Fasilitas & Keamanan")

    with st.form("form_keluhan_keamanan", clear_on_submit=True):
        col1, col2 = st.columns(2)
        jenis_laporan = col1.selectbox("Jenis Laporan", ["Keluhan Fasilitas", "Keamanan / Tamu"])
        kamar_area = col2.text_input("Kamar / Area", placeholder="Contoh: Kamar B02 / Gerbang")

        col3, col4 = st.columns([3, 1])
        deskripsi = col3.text_input("Deskripsi", placeholder="Jelaskan keluhan atau kejadian")
        status = col4.selectbox("Status", ["Menunggu", "Diproses", "Selesai", "Tercatat"])

        if st.form_submit_button("Simpan Laporan"):
            if not deskripsi.strip():
                st.warning("Deskripsi wajib diisi sebelum menyimpan laporan.")
            else:
                sekarang = pd.Timestamp.now()
                if jenis_laporan == "Keluhan Fasilitas":
                    st.session_state.tiket_keluhan.append({
                        "Kamar": kamar_area.strip() or "-",
                        "Laporan": deskripsi.strip(),
                        "Tanggal Masuk": sekarang.strftime("%d %b %Y"),
                        "Status": status,
                    })
                else:
                    area_prefix = f"[{kamar_area.strip()}] " if kamar_area.strip() else ""
                    st.session_state.keamanan.append({
                        "Waktu": sekarang.strftime("%d %b %Y, %H:%M"),
                        "Catatan Keamanan / Tamu": f"{area_prefix}{deskripsi.strip()}",
                        "Status": "Tercatat" if status == "Menunggu" else status,
                    })
                st.success("Laporan berhasil disimpan.")
                st.rerun()

    st.subheader("Tiket Keluhan Fasilitas Penyewa")
    edited_keluhan = st.data_editor(
        pd.DataFrame(st.session_state.tiket_keluhan),
        num_rows="dynamic",
        use_container_width=True,
        key="editor_keluhan",
    )
    st.session_state.tiket_keluhan = edited_keluhan.to_dict("records")

    st.subheader(" Keamanan & Administrasi Harian")
    edited_keamanan = st.data_editor(
        pd.DataFrame(st.session_state.keamanan),
        num_rows="dynamic",
        use_container_width=True,
        key="editor_keamanan",
    )
    st.session_state.keamanan = edited_keamanan.to_dict("records")