# One Egg, One Legendary Breakfast — Ronde 3 (replacement)

Bounty: `u-mfnakmal-one-egg-one-legendary-breakfast-92906f22`, $2 top-5.
Entry hidup (r2): win rate 31,9%, rank 796 — terburuk, harus diganti.
Deadline: 23:10 WIB 6 Des 2026.

## 3 varian konsep (angle BERBEDA, bukan rewording)

Kriteria pemilihan (eksplisit, sesuai urutan juri):
- **C1 — Nempel brief:** jelas piring sarapan selesai dari SATU telur + bahan dapur biasa.
- **C2 — Orisinal / mudah diingat:** ide terasa beda, bukan piring generik.
- **C3 — Bikin lapar di pandangan pertama:** warna, kilau, tekstur, uap, kuning telur.
- **C4 — Satu telur terlihat direntangkan:** hidangan terasa cerdik dan murah hati, bukan tipis.
- **C5 — Craft:** komposisi, cahaya, fokus melayani makanan.

### Varian A — "Sunny-Side Full English" (GUGUR)
Telur mata sapi dengan kuning runny di tengah piring, roti panggang, baked
beans, hash kentang, tomat panggang.
- C1 kuat, C3 kuat (kuning runny = pemicu lapar paling instan).
- **C2 LEMAH — trope paling umum di bounty ini.** Separuh field hampir pasti
  mengirim telur mata sapi + roti; juri sudah melihatnya puluhan kali
  (playbook: trope dominan = trope mati).
- **C4 LEMAH** — telur hanya satu item di antara banyak lauk; tidak ada yang
  menunjukkan telur itu "direntangkan", ia cuma ditaruh di piring.

### Varian B — "The Golden Tornado" (DIPILIH)
Satu telur dikocok lalu di-swirl menjadi selimut sutra emas yang menutupi
sepiring penuh nasi goreng sisa (nasi, kacang polong, wortel, bawang),
dengan satu bukaan kuning runny di lipatan depan dan uap naik.
- **C4 PALING KUAT — peregangan telur literal dan terlihat:** satu telur
  menjadi selimut yang menutupi seluruh piring. Juri bisa *melihat*
  resourcefulness-nya tanpa membaca teks.
- **C2 KUAT** — tornado omelette adalah teknik nyata yang dikenal, tapi
  jarang jadi angle entry; bukan piring biasa dengan sesuatu di atasnya.
- C3 kuat — emas mengkilap + kilau lipatan + uap + kuning yang mengalir.
- C1 kuat — jelas sarapan selesai di atas piring, bahan dapur polos.
- C5 — flat-lay top-down: piring dominan di tengah frame, kontras emas vs
  piring putih vs meja kayu hangat, garpu di samping sebagai jangkar
  "duduk dan makan".

### Varian C — "Cloud-Egg Sunrise" (GUGUR)
Putih telur dikocok jadi awan, kuning utuh di tengah seperti matahari,
di atas toast soldiers + tomat panggang + beans.
- C2 kuat (visual dramatis, bentuk awan mencolok).
- **C1/C4 LEMAH** — awan putih gampang dibaca juri vision sebagai
  meringue/dessert, bukan sarapan; porsi terasa tipis dan telur tidak
  terlihat direntangkan (kuning cuma ditaruh di atas awan).
- C3 sedang — cantik tapi kurang "lezat": tidak ada kilau berminyak,
  tidak ada saus/kuah, tidak ada momen makan.

## Keputusan: Varian B
Alasan: satu-satunya varian yang menang di **C4 (peregangan telur terbaca
secara visual)** sekaligus kuat di C2 dan C3. Varian A kalah di orisinalitas,
varian C kalah di keterbacaan brief. Playbook pemenang yang diterapkan:
satu scene + satu objek konkret (satu piring, satu tornado telur);
aksi/momen cerita (uap naik, kuning mengalir dari lipatan — bukan potret
statis); kontras warna (emas vs putih vs hijau vs cokelat kayu); angka
konkret di teks dalam gambar ("1 EGG", diizinkan dan dibaca juri):
"1 EGG, STRETCHED INTO A GOLDEN TORNADO / OVER LEFTOVER RICE, PEAS & ONION".

## Implementasi
- `main.py`, Python 3.13 stdlib SAJA (struct/zlib/math/random/os). PNG
  ditulis manual, font bitmap 5x7 di-embed untuk teks caption.
  Tanpa PIL/numpy/network/jam — seed tetap `20261206`.
- Gambar: flat-lay top-down 1024x1024 — meja kayu hangat, piring putih,
  gundukan nasi goreng (peas, wortel, bawang), spiral omelette emas
  dengan kilau lipatan, flek daun bawang + paprika, kolam kuning runny
  + tetesan di lipatan depan, 3 kolom uap, garpu baja di kanan piring,
  strip caption gelap di bawah dengan garis emas.

## Revisi genuine (edit kedua di sesi yang sama)
Setelah render pertama dilihat: spiral terbaca seperti cincin-cincin
terpisah (seperti cinnamon roll), bukan selimut telur. Diperbaiki:
stroke spiral diperlebar 30→38 px (menyatu jadi selimut kontinu),
bayangan lipatan dipertebal 12→16 px, kolam kuning ditarik 8 px ke dalam
lipatan depan supaya terbaca sebagai kuning yang keluar dari telur,
bukan blob terpisah. Render kedua dikonfirmasi lebih baik secara visual.

## Verifikasi lokal (6 Des 2026 ~13:14 UTC)
- `python3 main.py` → `/output/entry.png`, **42.090 byte** (batas 1.048.576),
  **1024x1024** (batas 1024x1024), PNG utuh (signature + IHDR benar,
  IDAT ter-decompress penuh 3.146.752 byte = 1024 baris x (1 + 1024x3)).
- Deterministik: 3x run (2x dari repo, 1x dari cwd lain) →
  sha256 `ddbde50463ede0b21a70f0d51b8ccdb2ce81cf0581863d6afc68c9076aa1f0fc`,
  byte-identik.
- Runtime ~0,28 detik (batas 60 detik). Tidak ada import di luar stdlib.
- TIDAK ada repo GitHub / bundle / submit — itu urusan koordinator.
