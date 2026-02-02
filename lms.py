import pandas as pd
import numpy as np

# ===============================
# PARAMETER LMS (FINAL)
# ===============================
MU = 0.00001
W0 = 0.0
JUMLAH_ITERASI = 5
BATAS_TAMPIL = 10
MAX_W = 1e6   # pengaman numerik

# ===============================
# FORMAT OUTPUT TERMINAL
# ===============================
def fmt(x):
    return f"{x:.3e}"

# ===============================
# BACA DATASET
# ===============================
df = pd.read_excel("Dataset_Manga.xlsx", sheet_name="Dataset")

x_raw = df["Jumlah Terjual"].values.astype(float)
d_raw = df["Pendapatan (ribu)"].values.astype(float)

# ===============================
# NORMALISASI DATA
# ===============================
x = x_raw / np.max(x_raw)
d = d_raw / np.max(d_raw)

# ===============================
# INISIALISASI
# ===============================
w = W0

# ===============================
# PROSES LMS
# ===============================
with pd.ExcelWriter("LMS_PROGRAM_MANGA_FINAL.xlsx", engine="openpyxl") as writer:

    for iterasi in range(1, JUMLAH_ITERASI + 1):
        hasil = []

        print(f"\n=== ITERASI {iterasi} (10 DATA TERAKHIR) ===")
        print(
            "Data |  x_n  |  d_n  |   w_awal   |     y      |     e      |     Δw     |   w_akhir"
        )

        for i in range(len(x)):
            # Perhitungan LMS
            y = w * x[i]
            e = d[i] - y
            delta_w = MU * e * x[i]
            w_baru = w + delta_w

            # Clamp bobot agar stabil
            w_baru = np.clip(w_baru, -MAX_W, MAX_W)

            hasil.append([
                i + 1,
                x[i],
                d[i],
                w,
                y,
                e,
                delta_w,
                w_baru
            ])

            w = w_baru

        # ===============================
        # TAMPILKAN 10 DATA TERAKHIR
        # ===============================
        for row in hasil[-BATAS_TAMPIL:]:
            print(
                f"{row[0]:4} | "
                f"{row[1]:5.3f} | "
                f"{row[2]:5.3f} | "
                f"{fmt(row[3]):>10} | "
                f"{fmt(row[4]):>10} | "
                f"{fmt(row[5]):>10} | "
                f"{fmt(row[6]):>10} | "
                f"{fmt(row[7]):>10}"
            )

        # ===============================
        # SIMPAN KE EXCEL
        # ===============================
        df_iter = pd.DataFrame(
            hasil,
            columns=[
                "Data ke",
                "x_norm",
                "d_norm",
                "w_awal",
                "y",
                "e",
                "Δw",
                "w_akhir"
            ]
        )

        df_iter.to_excel(writer, sheet_name=f"Iterasi{iterasi}", index=False)

    # ===============================
    # HASIL AKHIR
    # ===============================
    bobot_asli = w * (np.max(d_raw) / np.max(x_raw))

    pd.DataFrame({
        "Keterangan": [
            "Learning Rate",
            "Bobot Akhir (Normalisasi)",
            "Bobot Akhir (Skala Asli)"
        ],
        "Nilai": [
            MU,
            w,
            bobot_asli
        ]
    }).to_excel(writer, sheet_name="Hasil_Akhir", index=False)

# ===============================
# OUTPUT AKHIR TERMINAL
# ===============================
print("\n=== PROSES SELESAI ===")
print(f"Bobot akhir (normalisasi): {fmt(w)}")
print(f"Bobot akhir (skala asli): {fmt(bobot_asli)}")
