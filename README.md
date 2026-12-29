# Sakura Blush Lily

Animasi buket bunga lili dan sakura dalam bentuk ASCII art berwarna, dibuat pakai Python, NumPy, dan Pygame.

Versi ini sengaja dibuat polos—hanya menampilkan kanvas animasi buket bunganya saja tanpa panel kode yang diketik di bagian bawah maupun fitur rekam video (`imageio`), supaya skripnya lebih ringan dan langsung fokus ke visual.

## Yang Ditampilkan

Di dalam satu jendela `720 x 880`, program ini menggambar buket secara berlapis dari belakang ke depan:
- Kertas pembungkus belakang dengan tekstur karakter teks (`SAKURA`, `LILY`, `BLUSH`, dll.)
- Lipatan kertas krem dengan sedikit efek kilau warna per sel
- Pita merah muda di bagian bawah
- Tangkai, daun, dan tiga kuncup bunga
- Ranting kayu dengan kelopak bunga sakura yang bergoyang pelan
- Tiga bunga lili utama yang mekar bertahap lengkap dengan benang sarinya
- Kelopak sakura lepas yang lewat tertiup angin dan jatuh perlahan di depan

## Kebutuhan

- Python 3.8+
- `numpy`
- `pygame-ce`

## Cara Menjalankan

Clone repo ini (atau langsung simpan file `.py`-nya), lalu instal dua library yang dibutuhkan:

```bash
pip install numpy pygame-ce
```

Jalankan dari terminal:

```bash
python sakura_lily.py
```

Ukuran jendela otomatis menyesuaikan tinggi layar desktop (maksimal 90% tinggi layar) kalau layar yang dipakai lebih kecil dari 880 piksel.

## Kontrol

- `SPASI` : jeda atau lanjutkan animasi
- `R` : ulang animasi dari detik ke-0
- `ESC` atau tombol tutup jendela : keluar

## Cara Kerja Singkat

Semua bentuk statis (kertas, pita, daun, tangkai, ranting, bunga sakura) digenerate sekali di awal lewat fungsi `build_static()` memakai koordinat referensi gambar `896 x 1200`. Setiap titik menyimpan posisi `(x, y, z)`, warna, waktu muncul (`when`), bobot goyangan (`sway`), dan jenis permukaan (`kind`).

Khusus untuk tiga bunga lili utama (`class Lilies`), koordinat kelopak dan benang sarinya dihitung ulang tiap frame dengan operasi vektor NumPy supaya bisa mekar secara halus. Begitu melewati detik ke-7.6 (saat sudah mekar penuh), hasilnya di-cache supaya beban CPU turun.

Untuk bagian render ASCII:
1. Setiap karakter di `RAMP` dan `TEXTSET` dirender ke mask kecil berukuran `5 x 8` piksel.
2. Mask tersebut dikalikan ke 4096 kombinasi warna (16 level per channel RGB) dan disimpan sebagai ubin `uint32` di memori (`self.tiles`). Dengan cara ini, menggambar seluruh layar di tiap frame cukup lewat *array indexing*, bukan panggil `font.render()` ribuan kali.
3. Grid `z-buffer` dipakai untuk menentukan titik mana yang di depan serta memberi sedikit garis tepi gelap di sisi bentuk yang berada di belakang.
4. Terakhir, grid warna diperkecil lalu diperbesar lagi (`smoothscale`) dan di-blend secara aditif untuk memberi efek *glow* lembut.

## Mengubah Tampilan

Beberapa konstanta di bagian atas `sakura_lily.py` bisa langsung diedit kalau mau eksperimen:

- `WIDTH, HEIGHT, CW, CH = 720, 880, 5, 8`  
  Resolusi jendela dan ukuran satu sel karakter ASCII. Memperkecil `CW`/`CH` bikin gambar makin detail, tapi juga menaikkan jumlah sel yang dihitung per frame.
- `FPS = 60`  
  Target *frame rate*.
- `RAMP = " .':-=+*oxs#%&@"`  
  Urutan karakter ASCII dari paling gelap ke paling terang.
- `TEXTSET` dan `WORDS`  
  Kumpulan karakter serta kata yang dipakai untuk tekstur kertas pembungkus bagian belakang.

Kalau ingin mengubah warna bunga, posisi lili, atau kecepatan kamera *zoom-in*, bisa langsung cek `build_static()`, `Lilies.FLOWERS`, dan method `Scene.camera(t)`.

## Struktur File

```text
.
├── sakura_lily.py   # Skrip utama animasi buket
└── README.md        # Dokumentasi ini
```

## Lisensi

Bebas dipakai, diubah, atau dibagikan untuk belajar maupun proyek pribadi.
