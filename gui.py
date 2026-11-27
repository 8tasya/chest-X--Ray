
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import time
import random

from image_processor import ImageProcessor
from AES128 import AES128

# menghitung rata rata waktu eksekusi untuk hasil throughput yang stabil
def avg_time(func, repeat=10):
    times = []

    # warm-up ( menghitung waktu eksekusi beberapa kali)
    for _ in range(3):
        func()

    # mengukur waktu eksekusi fungsi sebanyak berapa kali
    for _ in range(repeat):
        start = time.perf_counter() #mencatat waktu sebelum prosesenkrispi mulai

        func()                      #menjalankan proses yang diukur 
        end = time.perf_counter()   # mencatat waktu selesai
        times.append(end - start)   # Menyimpan lama waktu eksekusi

    # mengurutkan seluruh hasil pengukuran waktu
    times.sort()

    # menentukan jumlah data yang akan dihapus
    cut = max(2, int(0.1 * len(times)))

    # menghapus nilai waktu yang terlalu kecil dan terlalu besar
    times = times[cut:-cut]

    # mengembalikan rata-rata waktu eksekusi
    return sum(times) / len(times) if times else 1e-9


class LEA_GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("IMPLEMENTASI ALGORITMA LIGHTWEIGHT ENCRYPTION ALGORITHM (LEA) UNTUK PENINGKATAN KEAMANAN DATA GAMBAR DIGITAL")
        self.root.geometry("1300x800")
        self.root.configure(bg="#0f172a")

        self.processor = ImageProcessor()

        #key  128-bit    
        self.key = bytes([1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16])

        # Nonce awal untuk mode CTR
        self.nonce = bytes([0]*8)
        
        #menyimpan lokasi file
        self.filepath = None

        tk.Label(root,
            text="IMPLEMENTASI ALGORITMA LIGHTWEIGHT ENCRYPTION ALGORITHM (LEA) UNTUK PENINGKATAN KEAMANAN DATA GAMBAR DIGITAL",
            font=("Segoe UI", 14, "bold"),
            fg="#38bdf8",
            bg="#0f172a",
            wraplength=1000,
            justify="center"
        ).pack(pady=10)

        main = tk.Frame(root, bg="#0f172a")
        main.pack(fill="both", expand=True)

        left = tk.Frame(main, bg="#1e293b", width=220)
        left.pack(side="left", fill="y", padx=10, pady=10)

        tk.Button(left, text="Pilih Gambar",
                  command=self.load_file,
                  bg="#3b82f6", fg="white", width=20).pack(pady=10)

        tk.Button(left, text="Proses Enkripsi",
                  command=self.process,
                  bg="#22c55e", fg="black", width=20).pack(pady=10)

        self.file_label = tk.Label(left, text="Belum ada file",
                                  wraplength=180,
                                  fg="white", bg="#1e293b")
        self.file_label.pack(pady=10)

        img_frame = tk.Frame(main, bg="#0f172a")
        img_frame.pack(side="right", fill="both", expand=True)

        self.img_original = self.create_box(img_frame, "PLAINTEXT")
        self.img_encrypt = self.create_box(img_frame, "CIPHERTEXT")
        self.img_decrypt = self.create_box(img_frame, "DECRYPTED (PLAINTEXT)")

        container = tk.Frame(root, bg="#0f172a")
        container.pack(fill="x", padx=10, pady=10)

        box = tk.Frame(container, bg="#1e293b", bd=2, relief="ridge")
        box.pack(fill="both", expand=True)

        tk.Label(box,
                 text="HASIL PROSES ENKRIPSI",
                 fg="#38bdf8",
                 bg="#1e293b",
                 font=("Segoe UI", 11, "bold")
        ).pack(fill="x", pady=5)

        frame_output = tk.Frame(box, bg="#1e293b")
        frame_output.pack(fill="both", expand=True, padx=10, pady=(0,10))

        scrollbar = tk.Scrollbar(frame_output)
        scrollbar.pack(side="right", fill="y")

        self.output = tk.Text(frame_output,
                              height=14,
                              bg="#020617",
                              fg="white",
                              font=("Consolas", 10),
                              yscrollcommand=scrollbar.set)

        self.output.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.output.yview)

    def create_box(self, parent, title):
        frame = tk.Frame(parent, bg="#1e293b", padx=10, pady=10)
        frame.pack(side="left", expand=True, fill="both", padx=5)

        tk.Label(frame, text=title,
                 fg="#38bdf8", bg="#1e293b").pack()

        label = tk.Label(frame, bg="#020617")
        label.pack(expand=True, fill="both")

        return label

    def load_file(self):
        path = filedialog.askopenfilename(
            title="Pilih Gambar",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg")]
        )
        if path:
            self.filepath = path
            self.file_label.config(text=path)
            self.show_image(path, self.img_original)

    def show_image(self, path, label):
        try:
            img = Image.open(path)
            img = img.resize((250, 250))
            img = ImageTk.PhotoImage(img)
            label.config(image=img)
            label.image = img
        except:
            label.config(text="Error", fg="red")

    def process(self):
        if not self.filepath:
            messagebox.showerror("Error", "Pilih gambar dulu")
            return

        self.output.delete(1.0, tk.END)
    
        #membaca data gambar menjadi data biner
        data = self.processor.read_image(self.filepath)
        import os

        img = Image.open(self.filepath)
        width, height = img.size

        folder_resolusi = os.path.basename(os.path.dirname(self.filepath))
        
        #menghitung ukuran data
        total_bytes = len(data)

        #mengubah ukuran data ke MB
        size_mb = total_bytes / (1024*1024)

        #menghitung jumlah blok 16 byte
        jumlah_blok = (total_bytes + 15)//16

        
        self.output.insert(tk.END, "=== INFORMASI DATA ===\n")
        self.output.insert(tk.END, f"Kategori Resolusi : {folder_resolusi}\n")
        self.output.insert(tk.END, f"Ukuran File        : {total_bytes} byte\n")
        self.output.insert(tk.END, f"Ukuran Data (MB)   : {size_mb:.4f} MB\n")
        self.output.insert(tk.END, f"Panjang Bit        : {total_bytes*8} bit\n")
        self.output.insert(tk.END, "Ukuran Blok        : 128 bit (16 byte)\n")
        self.output.insert(tk.END, f"Jumlah Blok Total  : {jumlah_blok}\n")
        self.output.insert(tk.END, f"Blok Penuh         : {total_bytes//16}\n")
        self.output.insert(tk.END, f"Sisa Byte          : {total_bytes%16}\n\n")

        
        self.output.insert(tk.END, "=== PLAINTEXT (10) ===\n")

        #menampilkan 10 blok plaintext pertama
        for i in range(min(10, jumlah_blok)):
            self.output.insert(tk.END, f"P[{i}] : {list(data[i*16:(i+1)*16])}\n")

        #menjalankan proses enkripsi lea mode ctr
        def run_lea():
            return self.processor.encrypt_ctr(data, self.key, self.nonce)
        
        #mengukur rata-rata waktu enkripsi
        waktu = avg_time(run_lea)

        #melakukan proses enkripsi
        cipher = run_lea()

        #menghitung th
        thr = size_mb / waktu
        
        #menyimpan hasil ciphertext
        with open("encrypt.png", "wb") as f:
            f.write(cipher)

        self.output.insert(tk.END, "\n=== CIPHERTEXT (10) ===\n")

        # menampilkan 10 blok ciphertext pertama
        for i in range(min(10, jumlah_blok)):
            self.output.insert(tk.END, f"C[{i}] : {list(cipher[i*16:(i+1)*16])}\n")

        # melakukan proses dekripsi menggunakan LEA CTR
        decrypt = self.processor.encrypt_ctr(cipher, self.key, self.nonce)
        
        #menyimpan hasil dekripsi
        with open("decrypt.png", "wb") as f:
            f.write(decrypt)

        self.output.insert(tk.END, "\n=== HASIL DEKRIPSI ===\n")
        self.output.insert(tk.END, "Data berhasil dikembalikan\n" if data == decrypt else "Error\n")

        #mengambil satu blok data
        start = len(data) // 2
        p1 = data[start:start+16]

        #menyalin blok data
        p2 = bytearray(p1)

        #mengubah 1 bit pada plaintext
        p2[0] ^= 1

        # Enkripsi dua blok menggunakan mode ECB
        c1 = self.processor.encrypt_ecb(p1, self.key)
        c2 = self.processor.encrypt_ecb(bytes(p2), self.key)
        
        #menghitung jumlah bit berubah
        diff_bits = sum(bin(a ^ b).count("1") for a, b in zip(c1, c2))

        # menghitung AE
        detail_ae = self.processor.avalanche_detail(c1, c2)

        self.output.insert(tk.END, "\n=== AVALANCHE EFFECT LEA ===\n")
        self.output.insert(tk.END, f"Bit Berubah  : {detail_ae['bit_berubah']}\n")
        self.output.insert(tk.END, f"Total Bit    : {detail_ae['total_bit']}\n\n")

        self.output.insert(tk.END, "Perhitungan:\n")
        self.output.insert(tk.END, "AE = Bit Berubah / Total Bit × 100%\n")
        self.output.insert(
            tk.END,
            f"   = {detail_ae['bit_berubah']} / {detail_ae['total_bit']} × 100%\n"
        )
        self.output.insert(
            tk.END,
            f"   = {detail_ae['ae']:.2f}%\n"
        )
        
        #inisialisasi AES pembanding
        aes = AES128()
        
        #round key AES
        if aes.round_keys is None or aes.last_key != self.key:
            aes.round_keys = aes.key_expansion(self.key)
            aes.last_key = self.key
        
        #menghitung AE aes
        c1_aes = aes.encrypt_block(p1, aes.round_keys)
        c2_aes = aes.encrypt_block(bytes(p2), aes.round_keys)

            # ================= AVALANCHE EFFECT AES =================
        detail_ae_aes = self.processor.avalanche_detail(c1_aes, c2_aes)

        self.output.insert(tk.END, "\n=== AVALANCHE EFFECT AES ===\n")
        self.output.insert(tk.END, f"Bit Berubah  : {detail_ae_aes['bit_berubah']}\n")
        self.output.insert(tk.END, f"Total Bit    : {detail_ae_aes['total_bit']}\n\n")

        self.output.insert(tk.END, "Perhitungan:\n")
        self.output.insert(tk.END, "AE = Bit Berubah / Total Bit × 100%\n")
        self.output.insert(tk.END,
            f"   = {detail_ae_aes['bit_berubah']} / {detail_ae_aes['total_bit']} × 100%\n")
        self.output.insert(tk.END,
            f"   = {detail_ae_aes['ae']:.2f}%\n")
          
        # ================= THROUGHPUT LEA =================
        detail_thr = self.processor.throughput(total_bytes, waktu)

        self.output.insert(tk.END, "\n=== THROUGHPUT LEA ===\n")
        self.output.insert(tk.END, f"Ukuran File    : {detail_thr['ukuran_byte']} byte\n")
        self.output.insert(tk.END, f"Ukuran Data    : {detail_thr['ukuran_mb']:.4f} MB\n")
        self.output.insert(tk.END, f"Waktu Enkripsi : {detail_thr['waktu']:.6f} detik\n\n")

        self.output.insert(tk.END, "Perhitungan:\n")
        self.output.insert(tk.END, "Throughput = Ukuran Data / Waktu Enkripsi\n")
        self.output.insert(tk.END,
            f"           = {detail_thr['ukuran_mb']:.4f} / {detail_thr['waktu']:.6f}\n")
        self.output.insert(tk.END,
            f"           = {detail_thr['throughput']:.4f} MB/s\n")
        def run_decrypt():
            return self.processor.encrypt_ctr(cipher, self.key, self.nonce)

        waktu_decrypt = avg_time(run_decrypt)

        detail_thr_dec = self.processor.throughput(total_bytes, waktu_decrypt)
        self.output.insert(tk.END, "\n=== THROUGHPUT DEKRIPSI LEA ===\n")
        self.output.insert(tk.END, f"Ukuran File    : {detail_thr_dec['ukuran_byte']} byte\n")
        self.output.insert(tk.END, f"Ukuran Data    : {detail_thr_dec['ukuran_mb']:.4f} MB\n")
        self.output.insert(tk.END, f"Waktu Dekripsi : {detail_thr_dec['waktu']:.6f} detik\n\n")

        self.output.insert(tk.END, "Perhitungan:\n")
        self.output.insert(tk.END, "Throughput = Ukuran Data / Waktu Dekripsi\n")
        self.output.insert(
            tk.END,
            f"           = {detail_thr_dec['ukuran_mb']:.4f} / {detail_thr_dec['waktu']:.6f}\n"
        )
        self.output.insert(
            tk.END,
            f"           = {detail_thr_dec['throughput']:.4f} MB/s\n"
        )
        def run_aes():
            return aes.encrypt_ctr(data, self.key, self.nonce)

        waktu_aes = avg_time(run_aes)

        cipher_aes = aes.encrypt_ctr(data, self.key, self.nonce)

        detail_thr_aes = self.processor.throughput(total_bytes, waktu_aes)

        self.output.insert(tk.END, "\n=== THROUGHPUT AES ===\n")
        self.output.insert(tk.END, f"Ukuran File    : {detail_thr_aes['ukuran_byte']} byte\n")
        self.output.insert(tk.END, f"Ukuran Data    : {detail_thr_aes['ukuran_mb']:.4f} MB\n")
        self.output.insert(tk.END, f"Waktu Enkripsi : {detail_thr_aes['waktu']:.6f} detik\n\n")
        self.output.insert(tk.END, "Perhitungan:\n")
        self.output.insert(tk.END, "Throughput = Ukuran Data / Waktu Enkripsi\n")
        self.output.insert(tk.END,
            f"           = {detail_thr_aes['ukuran_mb']:.4f} / {detail_thr_aes['waktu']:.6f}\n")
        self.output.insert(tk.END,
            f"           = {detail_thr_aes['throughput']:.4f} MB/s\n")
        def run_decrypt_aes():
            return aes.encrypt_ctr(cipher_aes, self.key, self.nonce)

        # Waktu dekripsi AES
        waktu_decrypt_aes = avg_time(run_decrypt_aes)

        # Hasil dekripsi AES
        decrypt_aes = aes.encrypt_ctr(cipher_aes, self.key, self.nonce)

        # throughput AES
        detail_thr_dec_aes = self.processor.throughput(total_bytes, waktu_decrypt_aes)
        self.output.insert(tk.END, "\n=== THROUGHPUT DEKRIPSI AES ===\n")
        self.output.insert(tk.END, f"Ukuran File     : {detail_thr_dec_aes['ukuran_byte']} byte\n")
        self.output.insert(tk.END, f"Ukuran Data     : {detail_thr_dec_aes['ukuran_mb']:.4f} MB\n")
        self.output.insert(tk.END, f"Waktu Dekripsi  : {detail_thr_dec_aes['waktu']:.6f} detik\n\n")

        self.output.insert(tk.END, "Perhitungan:\n")
        self.output.insert(tk.END, "Throughput = Ukuran Data / Waktu Dekripsi\n")
        self.output.insert(
            tk.END,
            f"           = {detail_thr_dec_aes['ukuran_mb']:.4f} / {detail_thr_dec_aes['waktu']:.6f}\n"
        )
        self.output.insert(
            tk.END,
            f"           = {detail_thr_dec_aes['throughput']:.4f} MB/s\n"
        )

        original_pixel = self.processor.read_pixels(self.filepath)
        decrypt_pixel = self.processor.read_pixels("decrypt.png")

        detail_mse = self.processor.mse_detail(original_pixel, decrypt_pixel)

        detail_mse_aes = self.processor.mse_detail(original_pixel, decrypt_pixel)
                
        # Mengubah list menjadi matriks 4×4
        def matrix4x4(data):
            return "\n".join(
                str(data[i:i+4]).replace(",", "")
                for i in range(0, 16, 4)
    )

        self.output.insert(tk.END, "\n=== THROUGHPUT DEKRIPSI AES ===\n")
        self.output.insert(
    tk.END,
    f"Jumlah Seluruh Piksel : {detail_mse['jumlah_pixel']}\n"
)
        self.output.insert(tk.END, "Nilai Piksel Asli (16)      : ")
        self.output.insert(tk.END, f"{detail_mse['original_pixel'][:16]}\n")

        self.output.insert(tk.END, "Nilai Piksel Dekripsi (16)  : ")
        self.output.insert(tk.END, f"{detail_mse['decrypted_pixel'][:16]}\n")

        self.output.insert(tk.END, "Selisih Piksel (16)         : ")
        self.output.insert(tk.END, f"{detail_mse['selisih'][:16]}\n")

        self.output.insert(tk.END, "Kuadrat Selisih (16)        : ")
        self.output.insert(tk.END, f"{detail_mse['kuadrat'][:16]}\n\n")

        self.output.insert(
            tk.END,
            f"Σ(I-K)^2 = {detail_mse['total_error']}\n\n"
        )

        self.output.insert(tk.END,"Perhitungan:\n")
        self.output.insert(
            tk.END,
            f"MSE = {detail_mse['total_error']} / {detail_mse['jumlah_pixel']}\n"
        )
        self.output.insert(
            tk.END,
            f"    = {detail_mse['mse']:.4f}\n"
        )
        self.output.insert(tk.END,"\n=== MSE AES ===\n")
        self.output.insert(
            tk.END,
            f"Jumlah Seluruh Piksel : {detail_mse_aes['jumlah_pixel']}\n"
        )
        
        self.output.insert(tk.END, "Nilai Piksel Asli (16)      : ")
        self.output.insert(tk.END, f"{detail_mse_aes['original_pixel'][:16]}\n")

        self.output.insert(tk.END, "Nilai Piksel Dekripsi (16)  : ")
        self.output.insert(tk.END, f"{detail_mse_aes['decrypted_pixel'][:16]}\n")

        self.output.insert(tk.END, "Selisih Piksel (16)         : ")
        self.output.insert(tk.END, f"{detail_mse_aes['selisih'][:16]}\n")

        self.output.insert(tk.END, "Kuadrat Selisih (16)        : ")
        self.output.insert(tk.END, f"{detail_mse_aes['kuadrat'][:16]}\n\n")
        self.output.insert(
            tk.END,
            f"Σ(I-K)^2 = {detail_mse_aes['total_error']}\n\n"
        )

        self.output.insert(tk.END,"Perhitungan:\n")
        self.output.insert(
            tk.END,
            f"MSE = {detail_mse_aes['total_error']} / {detail_mse_aes['jumlah_pixel']}\n"
        )
        self.output.insert(
            tk.END,
            f"    = {detail_mse_aes['mse']:.4f}\n"
        )
        self.show_image(self.filepath, self.img_original)
        self.show_image("decrypt.png", self.img_decrypt)
        self.img_encrypt.config(
            text="Encrypted Data (Binary)\nTidak dapat ditampilkan sebagai gambar",
            fg="#38bdf8"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = LEA_GUI(root)
    root.mainloop()

