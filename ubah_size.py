
from PIL import Image
from pathlib import Path
from tkinter import Tk, filedialog
import io

TARGET = 3_000_000  # 10 MB

# Pilih foto dari komputer
root = Tk()
root.withdraw()

file_foto = filedialog.askopenfilename(
    title="Pilih foto yang ingin diubah menjadi 10 MB",
    filetypes=[
        ("File gambar", "*.jpg *.jpeg *.png *.bmp *.webp")
    ]
)

root.destroy()

if not file_foto:
    print("Tidak ada foto yang dipilih.")
    raise SystemExit

try:
    img = Image.open(file_foto).convert("RGB")

    # Simpan gambar sebagai JPEG
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=95)
    data = buffer.getvalue()

    if len(data) > TARGET:
        print("Foto hasil JPEG sudah lebih dari 10 MB.")
        print("Silakan gunakan foto dengan resolusi lebih kecil.")
        raise SystemExit

    # Tambahkan segmen komentar JPEG yang valid
    hasil = bytearray(data[:2])
    sisa = TARGET - len(data)

    while sisa >= 4:
        ukuran = min(sisa, 65537)

        if 0 < sisa - ukuran < 4:
            ukuran -= 4 - (sisa - ukuran)

        if ukuran < 4:
            break

        hasil.extend(b"\xff\xfe")
        hasil.extend((ukuran - 2).to_bytes(2, "big"))
        hasil.extend(b"\x00" * (ukuran - 4))
        sisa -= ukuran

    hasil.extend(data[2:])

    # Simpan di folder yang sama dengan foto asli
    output = Path(file_foto).with_name(
        Path(file_foto).stem + "_3MB.jpg"
    )
    output.write_bytes(hasil)

    print("Foto tersimpan:", output)
    print("Ukuran file:", output.stat().st_size, "byte")

except Exception as e:
    print("Terjadi kesalahan:", e)
