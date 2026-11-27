class LEA:
    # Mask 32-bit agar seluruh hasil operasi tetap berada pada rentang 32-bit
    MASK32 = 0xFFFFFFFF

    # ==========================================================
    # Rotate Left (ROL)
    # Memutar bit ke kiri sebanyak r bit
    # ==========================================================
    def rol(self, x, r):
        return ((x << r) | (x >> (32 - r))) & self.MASK32

    # ==========================================================
    # Rotate Right (ROR)
    # Memutar bit ke kanan sebanyak r bit
    # ==========================================================
    def ror(self, x, r):
        return ((x >> r) | (x << (32 - r))) & self.MASK32

    # ==========================================================
    # Penjumlahan modulo 2^32
    # ==========================================================
    def add(self, x, y):
        return (x + y) & self.MASK32

    # ==========================================================
    # Mengubah blok 16 byte menjadi 4 word (32-bit)
    # ==========================================================
    def bytes_to_state(self, block):
        return [
            int.from_bytes(block[0:4], "little"),
            int.from_bytes(block[4:8], "little"),
            int.from_bytes(block[8:12], "little"),
            int.from_bytes(block[12:16], "little")
        ]

    # ==========================================================
    # Mengubah kembali state menjadi blok 16 byte
    # ==========================================================
    def state_to_bytes(self, state):
        return b"".join(word.to_bytes(4, "little") for word in state)

    # ==========================================================
    # Key Schedule
    # Membentuk 24 round key dari key 128-bit
    # ==========================================================
    def key_schedule(self, key):

        # Mengubah key menjadi empat word 32-bit
        T = self.bytes_to_state(key)

        # Konstanta delta LEA
        delta = [
            0xc3efe9db,
            0x44626b02,
            0x79e27c8a,
            0x78df30ec,
            0x715ea49e,
            0xc785da0a,
            0xe04ef22a,
            0xe5c40957
        ]

        # Menyimpan seluruh round key
        round_keys = []

        # Membentuk 24 round key
        for i in range(24):

            T[0] = self.rol(
                self.add(T[0], self.rol(delta[i % 8], i)),
                1
            )

            T[1] = self.rol(
                self.add(T[1], self.rol(delta[i % 8], i + 1)),
                3
            )

            T[2] = self.rol(
                self.add(T[2], self.rol(delta[i % 8], i + 2)),
                6
            )

            T[3] = self.rol(
                self.add(T[3], self.rol(delta[i % 8], i + 3)),
                11
            )

            # Setiap round terdiri dari 6 subkey
            round_keys.append([
                T[0],
                T[1],
                T[2],
                T[3],
                T[1],
                T[3]
            ])

        return round_keys

    # ==========================================================
    # Enkripsi satu blok data (128-bit)
    # ==========================================================
    def encrypt_block(self, block, round_keys):

        # Mengubah plaintext menjadi state
        X = self.bytes_to_state(block)

        # Proses enkripsi 24 round
        for i in range(24):

            rk = round_keys[i]

            X0 = self.rol(
                self.add(X[0] ^ rk[0], X[1] ^ rk[1]),
                9
            )

            X1 = self.ror(
                self.add(X[1] ^ rk[2], X[2] ^ rk[3]),
                5
            )

            X2 = self.ror(
                self.add(X[2] ^ rk[4], X[3] ^ rk[5]),
                3
            )

            X3 = X[0]

            X = [X0, X1, X2, X3]

        # Mengubah state menjadi ciphertext 16 byte
        return self.state_to_bytes(X)