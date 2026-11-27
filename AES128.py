class AES128:

    #tabel S-boc aes untuk proses subbyte
    S_BOX = [
    99,124,119,123,242,107,111,197,48,1,103,43,254,215,171,118,
    202,130,201,125,250,89,71,240,173,212,162,175,156,164,114,192,
    183,253,147,38,54,63,247,204,52,165,229,241,113,216,49,21,
    4,199,35,195,24,150,5,154,7,18,128,226,235,39,178,117,
    9,131,44,26,27,110,90,160,82,59,214,179,41,227,47,132,
    83,209,0,237,32,252,177,91,106,203,190,57,74,76,88,207,
    208,239,170,251,67,77,51,133,69,249,2,127,80,60,159,168,
    81,163,64,143,146,157,56,245,188,182,218,33,16,255,243,210,
    205,12,19,236,95,151,68,23,196,167,126,61,100,93,25,115,
    96,129,79,220,34,42,144,136,70,238,184,20,222,94,11,219,
    224,50,58,10,73,6,36,92,194,211,172,98,145,149,228,121,
    231,200,55,109,141,213,78,169,108,86,244,234,101,122,174,8,
    186,120,37,46,28,166,180,198,232,221,116,31,75,189,139,138,
    112,62,181,102,72,3,246,14,97,53,87,185,134,193,29,158,
    225,248,152,17,105,217,142,148,155,30,135,233,206,85,40,223,
    140,161,137,13,191,230,66,104,65,153,45,15,176,84,187,22
    ]
    
    #konstanta RCON untuk key expansion
    RCON = [1,2,4,8,16,32,64,128,27,54]

    def __init__(self):

        #menyimpan round key aes
        self.round_keys = None

        #menyimpan key terakhir
        self.last_key = None

    #mengganti setiap bytes menggunakan S-box
    def sub_bytes(self, s):
        for i in range(16):
            s[i] = self.S_BOX[s[i]]
        return s
 
    # menggeser posisi byte pada setiap baris
    def shift_rows(self, s):
        s[1], s[5], s[9], s[13] = s[5], s[9], s[13], s[1]
        s[2], s[6], s[10], s[14] = s[10], s[14], s[2], s[6]
        s[3], s[7], s[11], s[15] = s[15], s[3], s[7], s[11]
        return s
 
    # Operasi perkalian pada GF(2^8)
    def xtime(self, a):
        return ((a << 1) ^ 0x1B) & 0xFF if a & 0x80 else (a << 1)

    # mengolah satu kolom pada MixColumns
    def mix_single_column(self, a):
        t = a[0] ^ a[1] ^ a[2] ^ a[3]
        return [
            a[0] ^ t ^ self.xtime(a[0] ^ a[1]),
            a[1] ^ t ^ self.xtime(a[1] ^ a[2]),
            a[2] ^ t ^ self.xtime(a[2] ^ a[3]),
            a[3] ^ t ^ self.xtime(a[3] ^ a[0]),
        ]

    # mengolah seluruh kolom mengunakan mixcolumns
    def mix_columns(self, s):
        res = []
        for i in range(0, 16, 4):
            col = self.mix_single_column(s[i:i+4])
            res.extend(col)
        return res

    #menggabungkan state dengan round key menggunakan XOR
    def add_round_key(self, s, k):
        for i in range(16):
            s[i] ^= k[i]
        return s

    # mengubah key menjadi List 
    def key_expansion(self, key):
        key = list(key)

        #menyimpan key awal
        w = key[:]

        # membentuk bagian berikutnya
        for i in range(4, 44):
            temp = w[(i-1)*4:i*4]

            if i % 4 == 0:
                # Rotword
                temp = temp[1:] + temp[:1]
                
                #subword menggunakan S-box
                temp = [self.S_BOX[b] for b in temp]

                #menambahkan konstanta RCON
                temp[0] ^= self.RCON[(i//4)-1]
            
            # mengambil bagian sebelumnya
            prev = w[(i-4)*4:(i-3)*4]

            # XOR untuk membentuk bagian baru
            w.extend([temp[j] ^ prev[j] for j in range(4)])

        # menghasilkan 11 round key bagian baru
        return [w[i:i+16] for i in range(0,176,16)]

    # enkripsi satu bloj sata 128 bit   
    def encrypt_block(self, block, round_keys):

        # mengubah blok menjadi statse
        state = bytearray(block)
        
        # Round awal
        state = self.add_round_key(state, round_keys[0])
        
        #Round 1-9
        for r in range(1, 10):
            state = self.sub_bytes(state)
            state = self.shift_rows(state)
            state = self.mix_columns(state)
            state = self.add_round_key(state, round_keys[r])
        
        # round ke 10
        state = self.sub_bytes(state)
        state = self.shift_rows(state)
        state = self.add_round_key(state, round_keys[10])

        # menghasilkan ciphertext
        return bytes(state)

    
    #Enkrispi AES menggunakan mode CTR
    def encrypt_ctr(self, data, key, nonce):

        # membentuk round key jika key berubah
        if self.round_keys is None or self.last_key != key:
            self.round_keys = self.key_expansion(key)
            self.last_key = key

        # menyimpan hasil enkripsi
        result = bytearray()
        counter = 0
 
        # membaca data per blok 16 byte
        for i in range(0, len(data), 16):
            block = data[i:i+16]

            # membentuk nonce + counter
            counter_block = nonce + counter.to_bytes(8, 'little')

            # membuat keystream menggunakan AES
            keystream = self.encrypt_block(counter_block, self.round_keys)
            
            #XOR plaintext dengan keystream
            for j in range(len(block)):
                result.append(block[j] ^ keystream[j])

             # Counter bertambah setiap blok
            counter += 1

        # mengembalikan ciphertext
        return bytes(result)