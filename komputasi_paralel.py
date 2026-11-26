
import time
import os
import multiprocessing
import statistics

JUMLAH_DATA = [1_000_000, 5_000_000, 10_000_000]

JUMLAH_ULANG = 2
MAKSIMAL_PROSES = 4
BEBAN_PERHITUNGAN = 5

def hitung_data(data_awal, data_akhir):
    total = 0
    for angka in range(data_awal, data_akhir):
        nilai = angka

        for i in range(BEBAN_PERHITUNGAN):
            nilai = (nilai * 31 + i) % 1000003

        total += nilai

    return total

def proses_serial(jumlah_data):
    mulai = time.perf_counter()
    hasil = hitung_data(1, jumlah_data + 1)
    waktu = time.perf_counter() - mulai

    return hasil, waktu


def tugas_paralel(bagian):
    awal, akhir = bagian
    hasil = hitung_data(awal, akhir)
    return hasil, os.getpid()

def bagi_data(jumlah_data, jumlah_bagian):
    ukuran = jumlah_data // jumlah_bagian
    sisa = jumlah_data % jumlah_bagian

    bagian = []
    awal = 1

    for i in range(jumlah_bagian):
        tambahan = 1 if i < sisa else 0
        akhir = awal + ukuran + tambahan

        bagian.append((awal, akhir))
        awal = akhir

    return bagian

def proses_paralel(pool, jumlah_data, jumlah_proses):
  
    jumlah_bagian = jumlah_proses * 4

    bagian_data = bagi_data(
        jumlah_data,
        jumlah_bagian
    )

    mulai = time.perf_counter()


    hasil_bagian = pool.map(
        tugas_paralel,
        bagian_data
    )

    total = sum(item[0] for item in hasil_bagian)
    waktu = time.perf_counter() - mulai

   
    daftar_pid = sorted(
        set(item[1] for item in hasil_bagian)
    )

    return total, waktu, daftar_pid, bagian_data


if __name__ == "__main__":

    multiprocessing.freeze_support()

    print("=" * 65)
    print(" IMPLEMENTASI TEKNIK KOMPUTASI PARALEL")
    print(" MENGGUNAKAN MULTIPROCESSING PYTHON")
    print("=" * 65)

    jumlah_cpu = os.cpu_count() or 2
    jumlah_proses = min(jumlah_cpu, MAKSIMAL_PROSES)

    print("\nINFORMASI KOMPUTER")
    print("Jumlah CPU logis :", jumlah_cpu)
    print("Proses digunakan :", jumlah_proses)
    print("Pengulangan      :", JUMLAH_ULANG, "kali")

    
    print("\nMenyiapkan proses paralel...")

    with multiprocessing.Pool(
        processes=jumlah_proses
    ) as pool:

    
        for jumlah_data in JUMLAH_DATA:

            print("\n" + "=" * 65)
            print(f"PENGUJIAN {jumlah_data:,} DATA")
            print("=" * 65)

            

            print("\n[1] PENGUJIAN KOMPUTASI SERIAL")

            hasil_serial = []
            waktu_serial = []

            for percobaan in range(JUMLAH_ULANG):

                hasil, waktu = proses_serial(jumlah_data)

                hasil_serial.append(hasil)
                waktu_serial.append(waktu)

                print(
                    f"Percobaan {percobaan + 1}: "
                    f"{waktu:.4f} detik"
                )

            rata_serial = statistics.median(waktu_serial)

            print("\n[2] PENGUJIAN KOMPUTASI PARALEL")

            hasil_paralel = []
            waktu_paralel = []

            for percobaan in range(JUMLAH_ULANG):

                hasil, waktu, pid, bagian = proses_paralel(
                    pool,
                    jumlah_data,
                    jumlah_proses
                )

                hasil_paralel.append(hasil)
                waktu_paralel.append(waktu)

                print(
                    f"Percobaan {percobaan + 1}: "
                    f"{waktu:.4f} detik"
                )

            rata_paralel = statistics.median(waktu_paralel)

            print("\n[3] PEMBAGIAN DATA")

            for nomor, (awal, akhir) in enumerate(bagian, 1):
                print(
                    f"Bagian {nomor}: "
                    f"{awal:,} - {akhir - 1:,}"
                )

            print("\nPROSES YANG BEKERJA:")

            for nomor, process_id in enumerate(pid, 1):
                print(
                    f"Proses {nomor}: PID {process_id}"
                )

            print("\n[4] ANALISIS HASIL")

            speedup = rata_serial / rata_paralel

            efisiensi = (
                speedup / jumlah_proses
            ) * 100

            print(f"Waktu serial  : {rata_serial:.4f} detik")
            print(f"Waktu paralel : {rata_paralel:.4f} detik")
            print(f"Speedup       : {speedup:.2f} kali")
            print(f"Efisiensi     : {efisiensi:.2f}%")

            # Memeriksa kesamaan hasil
            validasi = (
                len(set(hasil_serial)) == 1
                and len(set(hasil_paralel)) == 1
                and hasil_serial[0] == hasil_paralel[0]
            )

            if validasi:
                print("Validasi      : HASIL SAMA")
            else:
                print("Validasi      : HASIL BERBEDA")

            # Kesimpulan pengujian
            if rata_paralel < rata_serial:
                print("Kesimpulan    : PARALEL LEBIH CEPAT")
            elif rata_paralel > rata_serial:
                print("Kesimpulan    : SERIAL LEBIH CEPAT")
            else:
                print("Kesimpulan    : WAKTU KEDUANYA SAMA")

    print("\n" + "=" * 65)
    print("SELURUH PENGUJIAN SELESAI")
    print("=" * 65)
