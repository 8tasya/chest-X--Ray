import os
import random
from PIL import Image

# ==========================
# Lokasi dataset asli
# ==========================
SOURCE_FOLDER = r"C:\chest X -Ray\chest X -Ray\dataset\archive\chest_xray"

# Folder hasil
OUTPUT_FOLDER = r"C:\chest X -Ray\chest X -Ray\dataset_resized"

# Resolusi tujuan
RESOLUTIONS = {
    "480p": (640, 480),
    "720p": (1280, 720),
    "1080p": (1920, 1080)
}

# ==========================
# Ambil semua gambar
# ==========================
image_paths = []

for root, dirs, files in os.walk(SOURCE_FOLDER):
    for file in files:
        if file.lower().endswith((".jpg", ".jpeg", ".png")):
            image_paths.append(os.path.join(root, file))

print(f"Total gambar ditemukan : {len(image_paths)}")

if len(image_paths) < 30:
    raise Exception("Jumlah gambar kurang dari 30!")

# Acak gambar
random.seed(42)      # agar hasil selalu sama
random.shuffle(image_paths)

# Ambil 30 gambar
selected_images = image_paths[:30]

# ==========================
# Buat folder output
# ==========================
for folder in RESOLUTIONS:
    os.makedirs(os.path.join(OUTPUT_FOLDER, folder), exist_ok=True)

# ==========================
# Resize dan simpan
# ==========================
index = 0

for folder, size in RESOLUTIONS.items():

    width, height = size

    for i in range(10):

        img_path = selected_images[index]

        img = Image.open(img_path).convert("L")   # grayscale

        img = img.resize((width, height))

        save_name = f"img_{i+1:02d}.png"

        save_path = os.path.join(
            OUTPUT_FOLDER,
            folder,
            save_name
        )

        img.save(save_path)

        print(f"{folder} --> {save_name}")

        index += 1

print("\n===================================")
print("Dataset berhasil dibuat.")
print("Lokasi :", OUTPUT_FOLDER)
print("===================================")