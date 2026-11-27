from lea import LEA
from PIL import Image


class ImageProcessor:

    # ==========================================================
    # Inisialisasi
    # ==========================================================
    def __init__(self):
        self.lea = LEA()
        self.round_keys = None
        self.last_key = None

    # ==========================================================
    # Membaca file gambar menjadi data biner
    # ==========================================================
    def read_image(self, path):
        with open(path, "rb") as f:
            return f.read()
    def read_pixels(self, path):
        img = Image.open(path).convert("L")
        return list(img.getdata())

    # ==========================================================
    # Membentuk Round Key LEA
    # ==========================================================
    def get_round_keys(self, key):

        if len(key) != 16:
            raise ValueError("Key harus 16 byte")

        if self.round_keys is None or self.last_key != key:
            self.round_keys = self.lea.key_schedule(key)
            self.last_key = key

        return self.round_keys

    # ==========================================================
    # Enkripsi/Dekripsi CTR
    # ==========================================================
    def encrypt_ctr(self, data, key, nonce):

        if len(nonce) != 8:
            raise ValueError("Nonce harus 8 byte")

        round_keys = self.get_round_keys(key)

        result = bytearray()

        counter = 0

        for i in range(0, len(data), 16):

            block = data[i:i + 16]

            counter_block = nonce + counter.to_bytes(8, "little")

            keystream = self.lea.encrypt_block(counter_block, round_keys)

            for j in range(len(block)):
                result.append(block[j] ^ keystream[j])

            counter += 1

        return bytes(result)

    # ==========================================================
    # Enkripsi satu blok (ECB)
    # ==========================================================
    def encrypt_ecb(self, block16, key):

        if len(block16) != 16:
            raise ValueError("Block harus 16 byte")

        round_keys = self.get_round_keys(key)

        return self.lea.encrypt_block(block16, round_keys)

    # ==========================================================
    # Mean Squared Error
    # ==========================================================
    def mse(self, original, decrypted):

        return sum(
            (o - d) ** 2
            for o, d in zip(original, decrypted)
        ) / len(original)

    # ==========================================================
    # Detail MSE
    # ==========================================================
    def mse_detail(self, original, decrypted):

        jumlah_pixel = len(original)

        selisih = []
        kuadrat = []

        total_error = 0

        for o, d in zip(original, decrypted):

            beda = o - d

            sq = beda * beda

            selisih.append(beda)

            kuadrat.append(sq)

            total_error += sq

        mse = total_error / jumlah_pixel

        return {

            "jumlah_pixel": jumlah_pixel,

            "original_pixel": list(original),

            "decrypted_pixel": list(decrypted),

            "selisih": selisih,

            "kuadrat": kuadrat,

            "total_error": total_error,

            "mse": mse

        }

    # ==========================================================
    # Avalanche Effect
    # ==========================================================
    def avalanche(self, c1, c2):

        diff = sum(
            bin(a ^ b).count("1")
            for a, b in zip(c1, c2)
        )

        total = len(c1) * 8

        return (diff / total) * 100

    # ==========================================================
    # Detail Avalanche Effect
    # ==========================================================
    def avalanche_detail(self, c1, c2):

        diff_bits = sum(
            bin(a ^ b).count("1")
            for a, b in zip(c1, c2)
        )

        total_bit = len(c1) * 8

        ae = (diff_bits / total_bit) * 100

        return {

            "ciphertext1": list(c1),

            "ciphertext2": list(c2),

            "bit_berubah": diff_bits,

            "total_bit": total_bit,

            "ae": ae

        }

    # ==========================================================
    # Throughput
    # ==========================================================
    def throughput(self, ukuran_byte, waktu):

        ukuran_mb = ukuran_byte / (1024 * 1024)

        throughput = 0

        if waktu > 0:
            throughput = ukuran_mb / waktu

        return {

            "ukuran_byte": ukuran_byte,

            "ukuran_mb": ukuran_mb,

            "waktu": waktu,

            "throughput": throughput

        }