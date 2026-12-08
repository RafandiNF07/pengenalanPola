# Pengelompokan Akor Gitar Akustik Menggunakan Ekstraksi Fitur Chroma-CQT dan Algoritma K-Means

## Laporan Tugas Proyek

**RAFANDI NOVA FITRA**

| **Komponen** | **Keterangan** |
|:------------------|:--------------------------------------------------------------|
| Judul Proyek      | Pengelompokan Akor Gitar Akustik Menggunakan Ekstraksi Fitur Chroma-CQT dan Algoritma K-Means |
| Nama Mahasiswa    | **RAFANDI NOVA FITRA** |
| NIM               | **12450111114** |
| Kelas             | **TEKNIK INFORMATIKA 5 C** |
| Dosen Pengampu    | **Fitri Insani, S.T., M.Kom.** |
| Program Studi     | **TEKNIK INFORMATIKA** |
| Mata Kuliah       | **PENGENALAN POLA** |
| Tanggal           | **8 Desember 2026** |

*Catatan: placeholder dalam tanda kurung siku pada Lampiran A wajib diganti sebelum dikumpulkan.*

<div style="page-break-after: always;"></div>

# Abstrak

Pengenalan akor dari rekaman audio merupakan salah satu permasalahan penting dalam *music information retrieval*, tetapi pendekatan yang dominan bersifat terbimbing dan memerlukan label dalam jumlah besar. Penelitian ini menguji pendekatan tanpa pengawasan untuk mengelompokkan rekaman genjrengan gitar akustik ke dalam enam akor, yaitu A, Am, D, Dm, E, dan Em. Dataset terdiri atas 104 berkas WAV stereo 48 kHz yang masing-masing berisi satu genjrengan satu akor. Setiap rekaman diubah menjadi mono 22.050 Hz, dipotong bagian senyapnya, lalu diambil *window* tetap 1,5 detik pada posisi genjrengan. Fitur harmonik diekstraksi melalui *Constant-Q Transform* (CQT) dengan 84 bin, dilanjutkan kompresi logaritmik `log1p(1000·power)`, pelipatan oktaf menjadi 12 *pitch class*, agregasi temporal, dan normalisasi L2, sehingga setiap rekaman diwakili vektor 12 dimensi. K-Means dijalankan secara *unsupervised* dengan *k* = 6, `n_init=20`, dan `random_state=0`. Nomor klaster dipetakan ke label akor menggunakan *Hungarian matching* hanya untuk keperluan evaluasi. Pada seluruh 104 rekaman, 103 terkelompok sesuai label, dengan *accuracy* dan *purity* 99,04%, ARI 0,976, serta NMI 0,979. Evaluasi *holdout* berulang 30 kali menurunkan *accuracy* menjadi 0,8656 ± 0,1274, sehingga generalisasi pada dataset sekecil ini belum stabil. Satu rekaman D masuk ke klaster Dm karena vektor fiturnya berada di perbatasan antara kedua klaster, sehingga perbedaan F# dan F terutama lemah dan tidak dominan. Meskipun demikian, *silhouette* tertinggi justru pada *k* = 3, sehingga pemilihan *k* = 6 didasarkan pada tujuan domain. Temuan ini menunjukkan potensi Chroma-CQT dan K-Means untuk pengelompokan akor pada dataset kecil yang relatif terkontrol, sekaligus menegaskan perlunya evaluasi *holdout* dan data yang lebih beragam.

**Kata kunci:** Chroma; Constant-Q Transform; K-Means; clustering; akor gitar; music information retrieval

<div style="page-break-after: always;"></div>

# Bab 1: Pendahuluan

## 1.1 Latar Belakang

Musik merupakan sinyal akustik yang kaya informasi. Di dalamnya terkandung nada, timbre, ritme, dinamika, dan struktur harmonik yang saling berinteraksi. Salah satu deskriptor tingkat tinggi yang paling penting untuk memahami struktur harmonik adalah akor, yaitu kumpulan nada yang dibunyikan secara bersamaan dan membentuk suatu fungsi harmonik tertentu. Kemampuan mengenali akor secara otomatis dari rekaman audio merupakan fondasi bagi berbagai aplikasi, mulai dari transkripsi musik, pencarian berbasis konten, sistem pendukung latihan gitar, hingga analisis komposisi dan aransemen [11], [3].

*Automatic chord recognition* (ACR) telah berkembang pesat selama dua dekade terakhir. Pendekatan awal umumnya menggunakan pencocokan templat (*template matching*) pada representasi chroma, kemudian berkembang ke model probabilistik seperti *hidden Markov model*, dan belakangan didominasi oleh metode pembelajaran mendalam [11], [3]. Sebagian besar metode tersebut bersifat terbimbing (*supervised*) dan membutuhkan data berlabel dalam jumlah besar. Padahal, pelabelan akor secara manual membutuhkan waktu, keahlian musik, dan konsistensi antar-anotator. Kebutuhan label yang besar menjadi hambatan tersendiri, terutama untuk instrumen dengan variasi *voicing* dan teknik permainan yang tinggi seperti gitar.

Salah satu alternatif yang menarik adalah pendekatan tanpa pengawasan (*unsupervised*), yaitu mengelompokkan rekaman berdasarkan kemiripan fitur tanpa menggunakan label selama proses pembelajaran. *Clustering* berbasis chroma telah lama digunakan untuk menganalisis struktur tonal, misalnya untuk mengelompokkan pola *beat-chroma* pada basis data musik besar [5], mengelompokkan rekaman berdasarkan kunci [6], dan mensegmentasi audio berdasarkan perubahan kunci [7]. Pendekatan ini tidak menjanjikan akurasi setinggi model terbimbing, tetapi menawarkan kemudahan implementasi, interpretabilitas, dan tidak adanya ketergantungan pada label.

Representasi fitur yang paling sering digunakan untuk analisis harmonik adalah chroma atau *pitch class profile* (PCP). Chroma meringkas spektrum audio menjadi 12 dimensi yang merepresentasikan dua belas kelas nada dalam satu oktaf, yaitu C, C#, D, D#, E, F, F#, G, G#, A, A#, dan B [4], [3]. Dengan representasi ini, nada-nada yang berjarak satu oktaf dianggap identik, sehingga informasi oktaf dan *voicing* dibuang. Pembuangan tersebut merupakan kelemahan sekaligus kekuatan: di satu sisi informasi timbre dan register hilang, tetapi di sisi lain representasi menjadi invarian terhadap perbedaan oktaf dan lebih fokus pada kandungan harmonik.

Untuk memperoleh chroma yang baik, diperlukan transformasi waktu-frekuensi yang resolusinya sesuai dengan persepsi musik. *Constant-Q Transform* (CQT) adalah pilihan yang tepat karena jarak antar-bin frekuensinya bersifat geometris, sejajar dengan tangga nada kromatik (12-TET). Berbeda dengan *Short-Time Fourier Transform* (STFT) yang memiliki resolusi frekuensi linier, CQT memberikan resolusi yang lebih baik pada frekuensi rendah dan resolusi waktu yang lebih baik pada frekuensi tinggi [1], [2]. Sifat ini membuat CQT sangat cocok untuk analisis nada dan akor.

Gitar akustik memiliki karakteristik yang menantang. Satu akor dapat dimainkan pada beberapa posisi berbeda di *fretboard*, dengan jumlah senar yang dibunyikan bervariasi, dan dengan pola genjrengan yang berbeda. Setiap senar juga menghasilkan harmonik yang kaya, sehingga spektrum akor memuat komponen harmonik dan *bleed* antar-*pitch class* di samping nada-nada penyusun akor. Beberapa penelitian telah mengeksplorasi pengenalan akor gitar, baik melalui analisis audio saja, kombinasi audio dan video, maupun pendekatan pembelajaran mendalam dengan augmentasi data fisik [8], [9], [10]. Namun, sebagian besar penelitian tersebut menggunakan klasifikasi terbimbing dan dataset yang relatif besar atau terkontrol.

Penelitian ini mengambil arah yang berbeda: menggunakan pendekatan *unsupervised* untuk mengelompokkan rekaman genjrengan gitar akustik ke dalam enam akor, yaitu A, Am, D, Dm, E, dan Em. Dataset yang digunakan relatif kecil, yaitu 104 rekaman, dengan satu genjrengan satu akor per berkas. Fitur yang digunakan adalah Chroma-CQT 12 dimensi yang telah melalui kompresi logaritmik dan normalisasi L2. Algoritma yang digunakan adalah K-Means dengan *k* = 6. Label akor tidak digunakan selama proses *clustering*; label hanya dipakai setelah *clustering* selesai untuk memetakan nomor klaster ke label dan mengevaluasi hasilnya. Karena itu, penelitian ini dapat dipandang sebagai studi eksploratif untuk melihat sejauh mana struktur harmonik yang terkandung dalam Chroma-CQT dapat dipisahkan oleh K-Means pada dataset yang kecil dan relatif homogen, sekaligus mengukur seberapa jauh hasil tersebut bertahan ketika *centroid* diuji pada sampel yang tidak ikut pembentukan model.

## 1.2 Rumusan Masalah

Berdasarkan latar belakang di atas, rumusan masalah penelitian ini adalah sebagai berikut.

1. Bagaimana mengubah sinyal audio gitar akustik menjadi fitur 12 dimensi melalui CQT, kompresi logaritmik, pelipatan chroma, rata-rata temporal, dan normalisasi L2?
2. Apakah fitur Chroma-CQT dapat mengelompokkan enam akor (A, Am, D, Dm, E, dan Em) dengan K-Means *k* = 6 tanpa memakai label sebagai fitur selama pembentukan model?
3. Seberapa sesuai hasil pengelompokan dibandingkan label asli ketika diukur dengan *Hungarian matching*, *accuracy* pasca-pemetaan, *purity*, ARI, dan NMI, baik pada seluruh 104 sampel maupun pada *Repeated Stratified Holdout* 30 kali?

## 1.3 Tujuan

Tujuan yang ingin dicapai dalam proyek ini adalah sebagai berikut.

1. Membangun pipeline ekstraksi yang mengubah 104 berkas WAV 48 kHz stereo menjadi matriks fitur 104 &times; 12 dengan urutan *pitch class* C, C#, D, D#, E, F, F#, G, G#, A, A#, dan B.
2. Menjalankan K-Means pada kandidat *k* = 2 sampai *k* = 10 dengan `n_init=20` dan `random_state=0`, lalu menetapkan *k* = 6 berdasarkan enam kategori akor yang diuji, bukan berdasarkan *silhouette* tertinggi.
3. Mengukur kesesuaian partisi dengan label asli memakai *Hungarian matching* serta *accuracy* pasca-pemetaan, *purity*, ARI, NMI, dan *precision*/*recall*/*F1* per kelas.
4. Menguji kestabilan hasil melalui *silhouette* dan *inertia* untuk *k* = 2 sampai *k* = 10, pengulangan *seed*, dan *Repeated Stratified Holdout* 30 kali dengan pembagian 72 sampel untuk pembentukan model dan 32 sampel untuk evaluasi.
5. Menyusun pembahasan yang jujur mengenai performa, keterbatasan, dan peluang pengembangan metode.

## 1.4 Batasan Penelitian

Agar ruang lingkup penelitian jelas, ditetapkan batasan-batasan berikut.

- Dataset terdiri atas 104 rekaman WAV dengan enam akor mayor dan minor dasar, yaitu A, Am, D, Dm, E, dan Em. Akor lain seperti akor ketujuh, *sus*, *diminished*, atau *augmented* tidak termasuk.
- Setiap berkas berisi satu genjrengan satu akor. Penelitian ini tidak menangani progresi akor atau perubahan akor di dalam satu rekaman.
- Data direkam dalam satu sesi dengan satu gitar akustik dan satu konfigurasi perekaman. Variasi pemain, gitar, mikrofon, dan lingkungan belum tercakup.
- Nama berkas menunjukkan tiap akor direkam pada waktu berbeda (misalnya Dm 23.57, D 00.11, A 00.46), dan puncak amplitudo berbeda antar kelas (D 0,540, E 0,725). Klaster dapat menangkap perbedaan kondisi rekaman (misalnya kekerasan petik, posisi mikrofon, penyelarasan) di samping perbedaan akor; pemisahan menjadi satu sesi rekaman sebagai satu-satunya sesi adalah confound yang dicatat pada batasan ini.
- Pipeline utama tidak melakukan pembagian latih-uji terbimbing dan tidak melakukan validasi silang pada tahap pembentukan klaster. K-Means dijalankan pada seluruh 104 sampel, sehingga metrik evaluasinya bersifat *in-sample* dan deskriptif. Pembagian 72/32 hanya dipakai pada evaluasi *holdout* untuk menguji kestabilan.
- Algoritma yang digunakan hanya K-Means. Perbandingan dengan algoritma *clustering* lain atau model klasifikasi terbimbing tidak dilakukan dalam penelitian ini.
- Label akor hanya digunakan untuk memetakan nomor klaster ke label melalui *Hungarian matching* dan untuk menghitung metrik evaluasi. Label tidak digunakan sebagai fitur atau selama proses K-Means.

<div style="page-break-after: always;"></div>

# Bab 2: Dataset dan Pra-pemrosesan

## 2.1 Sumber dan Karakteristik Data

Data penelitian terdiri atas 104 rekaman gitar akustik yang dikumpulkan pada subfolder berdasarkan label akornya; setiap berkas WAV berisi satu genjrengan satu akor. Jumlah total adalah 104, terbagi ke dalam enam kelas: `a`, `am`, `d`, `dm`, `e`, dan `em`. Ringkasan jumlah dan durasi per kelas disajikan pada Tabel 1.

**Tabel 1:** Karakteristik dataset per kelas akor.

| Akor | Jumlah berkas | Durasi min (s) | Durasi rata-rata (s) | Durasi maks (s) | Puncak amplitudo |
|:-----|--------------:|---------------:|---------------------:|----------------:|-----------------:|
| A    | 17            | 5,44           | 6,08                 | 7,04            | 0,694            |
| Am   | 18            | 5,44           | 6,09                 | 6,72            | 0,705            |
| D    | 17            | 3,68           | 5,56                 | 6,40            | 0,540            |
| Dm   | 18            | 4,48           | 5,79                 | 7,36            | 0,591            |
| E    | 17            | 5,12           | 6,03                 | 6,72            | 0,725            |
| Em   | 17            | 4,64           | 5,36                 | 7,04            | 0,749            |
| **Total** | **104**  | **3,68**       | **5,82**             | **7,36**        | **0,749**        |

Seluruh berkas memiliki *sampling rate* asli 48 kHz dan dua kanal (stereo). Durasi berkas berkisar antara 3,68 dan 7,36 detik, dengan rata-rata 5,82 detik dan simpangan baku 0,635 detik. Puncak amplitudo berada pada rentang 0,252 sampai 0,749, sehingga tidak ada berkas yang mengalami *clipping* (puncak mendekati atau melebihi 1,0). Tidak adanya *clipping* penting karena proses ekstraksi fitur mengasumsikan sinyal masih berada dalam rentang representasi yang wajar.

Dari sisi keseimbangan kelas, jumlah sampel per kelas berada pada rentang 17 sampai 18, dengan rasio kelas terbesar terhadap terkecil sebesar 18/17 &asymp; 1,06. Dataset dapat dikatakan relatif seimbang secara alami. Keseimbangan ini bukan hasil *class balancing* sintetis, melainkan konsekuensi dari cara data dikumpulkan. Konsekuensinya, perbedaan performa antar kelas pada Bab 4 tidak dapat diatribusikan pada ketidakseimbangan jumlah sampel; kedua kelas yang bermasalah, yaitu D dan Dm, justru berukuran 17 dan 18 berkas.

**Tabel 2:** Contoh enam berkas, satu dari setiap kelas akor.

| Akor | Berkas | *Sampling rate* | Kanal | Durasi (s) | Puncak | *Clipped* |
|:-----|:-------|-----------------:|------:|-----------:|-------:|:---------:|
| A    | `5 Okt 00.46.wav` | 48.000 | 2 | 6,24 | 0,569 | Tidak |
| Am   | `5 Okt 00.56(2).wav` | 48.000 | 2 | 6,40 | 0,636 | Tidak |
| D    | `5 Okt 00.11.wav` | 48.000 | 2 | 5,60 | 0,370 | Tidak |
| Dm   | `4 Okt 23.57(2).wav` | 48.000 | 2 | 7,04 | 0,391 | Tidak |
| E    | `5 Okt 00.37(2).wav` | 48.000 | 2 | 6,24 | 0,661 | Tidak |
| Em   | `em 1.wav` | 48.000 | 2 | 4,64 | 0,540 | Tidak |

Satu hal yang perlu ditegaskan adalah tidak adanya pembagian latih-uji terbimbing pada pipeline utama. K-Means adalah algoritma *unsupervised*, sehingga seluruh 104 sampel digunakan untuk proses *clustering*. Label akor tidak dimasukkan sebagai fitur, tetapi tetap disimpan untuk keperluan evaluasi setelah *clustering* selesai. Sebagai pemeriksaan tambahan terhadap kestabilan, diterapkan *Repeated Stratified Holdout* 30 kali yang membagi data menjadi 72 sampel pembentukan model dan 32 sampel evaluasi pada setiap iterasi. Tabel 3 merangkum pembagian data secara eksplisit.

**Tabel 3:** Pembagian data pada eksperimen.

| Tahap | Jumlah | Keterangan |
|:------|-------:|:-----------|
| Dataset audio | 104 | Seluruh berkas WAV |
| Data untuk ekstraksi dan *clustering* (seluruh dataset) | 104 | Dipakai K-Means *full-data*; label diberikan setelah *Hungarian matching* |
| Subset pembentukan model pada *holdout* | 72 (69,23%) | Pembentukan K-Means dan *Hungarian matching* hanya di sini, tiap iterasi |
| Subset evaluasi pada *holdout* | 32 (30,77%) | Ditugaskan ke *centroid* terdekat melalui `predict`, tanpa *refit* |
| Pembagian latih-uji terbimbing | Tidak dilakukan | Tidak relevan untuk *unsupervised*; diganti *Repeated Stratified Holdout* |
| Label untuk evaluasi | 104 | Tidak masuk sebagai fitur K-Means |

Komposisi *holdout* tetap pada setiap iterasi karena pembagian bersifat *stratified*. Subset pembentukan model berisi A=12, Am=12, D=12, Dm=12, E=12, dan Em=12. Subset evaluasi berisi A=5, Am=6, D=5, Dm=6, E=5, dan Em=5. Karena komposisi kelas konstan, variasi hasil antar iterasi berasal dari perbedaan sampel yang masuk ke masing-masing subset, bukan dari pergeseran proporsi kelas.

Ketiadaan pembagian latih-uji pada pipeline utama memiliki implikasi metodologis yang penting. Metrik *accuracy*, *precision*, *recall*, dan *F1-score* yang dilaporkan pada Bab 4 menggambarkan seberapa baik klaster yang terbentuk cocok dengan label pada data yang sama yang digunakan untuk membentuk klaster. Angka tersebut bukan estimasi performa pada data baru. Untuk *clustering*, evaluasi *holdout* dapat dilakukan dengan membentuk K-Means pada subset pembentukan model, kemudian menetapkan setiap sampel evaluasi ke *centroid* terdekat, dan memetakan klaster ke label menggunakan informasi dari subset pembentukan model saja. Pendekatan tersebut diterapkan pada Bab 4 sebagai pemeriksaan kestabilan.

## 2.2 Pra-pemrosesan

Pipeline pra-pemrosesan dijalankan per berkas dengan urutan tetap. Setiap langkah memiliki tujuan yang spesifik dan parameter yang eksplisit, seperti dirangkum pada Tabel 4.

**Tabel 4:** Langkah pra-pemrosesan yang dijalankan.

| Langkah | Parameter | Tujuan | Status |
|:--------|:----------|:-------|:-------|
| Konversi ke mono | Rata-rata kanal | Menyeragamkan representasi | Dilakukan |
| *Resampling* | 48 kHz &rarr; 22.050 Hz | Mengurangi biaya komputasi, mempertahankan harmonik relevan | Dilakukan |
| *Trim* senyap | `top_db=30` | Menghapus jeda awal dan akhir | Dilakukan |
| Deteksi genjrengan | RMS, *frame* 2048, hop 512, *smoothing* 5 titik, 3 detik pertama | Menemukan awal genjrengan, menghindari klik tombol rekam | Dilakukan |
| *Window* tetap | 1,5 detik (33.075 sampel) | Menyeragamkan panjang segmen | Dilakukan |
| *Zero padding* | Bila segmen &lt; 1,5 detik | Menjaga panjang tetap | Dilakukan bila perlu |
| Kompresi logaritmik | `log1p(1000 × power)` | Mengangkat nada lemah | Dilakukan |
| Normalisasi L2 | v&#770; = *v*/‖*v*‖<sub>2</sub> | Menghilangkan pengaruh kenyaringan | Dilakukan |
| *Denoising* khusus | — | Menghilangkan derau latar | Tidak dilakukan |
| Augmentasi audio | — | Menambah variasi data | Tidak dilakukan |
| *Class balancing* sintetis | — | Menyeimbangkan kelas | Tidak dilakukan |
| Standardisasi z-score | — | Menyeragamkan skala fitur | Tidak dilakukan |

Konversi ke mono dilakukan dengan merata-ratakan kanal kiri dan kanan. Langkah ini menghilangkan perbedaan level antar-kanal dan menyederhanakan sinyal menjadi satu deret waktu. *Resampling* ke 22.050 Hz dilakukan karena laju tersebut merupakan standar yang umum dalam analisis musik dan masih mempertahankan komponen harmonik yang relevan hingga 11.025 Hz. Untuk akor gitar, komponen fundamental dan harmonik awal berada jauh di bawah batas tersebut, sehingga penurunan *sampling rate* tidak menghilangkan informasi yang penting.

*Trim* senyap menggunakan ambang 30 dB di bawah puncak. Bagian sinyal yang lebih pelan dari ambang tersebut dianggap bukan bagian dari genjrengan yang dianalisis, misalnya jeda sebelum rekaman dimulai atau peluruhan akhir yang sudah sangat lemah. Setelah *trim*, posisi genjrengan dideteksi dengan mencari puncak energi RMS yang telah dihaluskan pada tiga detik pertama. Pendekatan ini dipilih karena tombol rekam dan berhenti sering menghasilkan bunyi klik impulsif. Klik tersebut memiliki energi tinggi dalam waktu sangat singkat, tetapi setelah penghalusan RMS energinya menyebar dan kalah dari genjrengan enam senar yang berlangsung lebih lama. Dengan demikian, puncak RMS yang dihaluskan lebih merepresentasikan awal genjrengan daripada klik perekaman.

Dari posisi genjrengan, diambil *window* tetap sepanjang 1,5 detik atau 33.075 sampel pada 22.050 Hz. *Window* ini menghasilkan 65 *frame* CQT untuk semua berkas, sehingga seluruh vektor fitur memiliki dimensi temporal yang sama. Jika segmen yang tersedia lebih pendek dari 1,5 detik, dilakukan *zero padding* agar panjangnya tetap. Pada dataset ini, seluruh berkas menghasilkan 65 *frame*, sehingga tidak ada perbedaan jumlah *frame* antar-berkas.

Kompresi logaritmik diterapkan pada *power* CQT, bukan pada magnitudo linier. Tujuannya adalah mengangkat komponen bernada lemah yang sering menjadi pembeda akor mayor dan minor. Sebagai contoh, nada ketiga pada akor mayor atau minor biasanya hanya dibunyikan pada satu senar, sehingga energinya jauh lebih kecil daripada nada dasar yang mungkin dibunyikan pada beberapa senar. Pada skala linier, nada ketiga tersebut dapat tenggelam. Dengan kompresi logaritmik, perbedaan energi yang besar dipetakan ke skala yang lebih terkendali, sehingga nada ketiga tetap memberikan kontribusi pada vektor chroma. Teknik kompresi logaritmik merupakan praktik yang lazim dalam analisis chroma dan *chord recognition* [3], [4].

Normalisasi L2 dilakukan setelah vektor chroma 12 dimensi diperoleh. Setiap vektor dibagi dengan norma Euclidean-nya sehingga memiliki panjang satu. Langkah ini penting karena K-Means menggunakan jarak Euclidean. Untuk dua vektor satuan *x* dan *y*, jarak Euclidean ekuivalen dengan jarak kosinus, sehingga perbedaan kenyaringan antar-rekaman tidak lagi mendominasi jarak dan yang dibandingkan adalah bentuk profil chroma. Normalisasi ini berbeda dari standardisasi z-score: L2 tidak memusatkan data ke rata-rata nol dan tidak membagi per fitur, melainkan menormalkan panjang vektor sebagai satu kesatuan.

Beberapa langkah yang sering muncul dalam literatur, tetapi tidak dilakukan dalam penelitian ini, perlu disebutkan secara eksplisit. Pertama, tidak ada *denoising* khusus. *Trim* hanya menghapus senyap, bukan derau latar yang muncul bersamaan dengan genjrengan. Rekaman dalam dataset ini relatif bersih dan tidak *clipping*, sehingga *denoising* tidak dianggap prioritas. Kedua, tidak ada augmentasi audio seperti *pitch shift*, *time stretch*, penambahan derau, atau perubahan *equalization*. Ketiga, tidak ada *class balancing* sintetis karena jumlah sampel per kelas sudah relatif seimbang. Keempat, tidak ada standardisasi z-score terpisah berdasarkan data latih, karena tidak ada pembagian latih-uji dan karena fitur chroma sudah dinormalisasi L2. Ketiadaan langkah-langkah tersebut membatasi klaim yang boleh dibuat: hasil berlaku untuk rekaman bersih dengan satu konfigurasi perekaman, bukan untuk kondisi lapangan yang bising atau beragam.

<div style="page-break-after: always;"></div>

# Bab 3: Ekstraksi Fitur dan Metodologi

## 3.1 Ekstraksi Fitur Chroma-CQT

Pipeline ekstraksi fitur mengubah setiap berkas audio menjadi satu vektor 12 dimensi. Alur utamanya adalah CQT &rarr; *power* &rarr; kompresi logaritmik &rarr; pelipatan oktaf menjadi chroma &rarr; rata-rata temporal &rarr; normalisasi L2. Seluruh perhitungan diimplementasikan menggunakan pustaka `librosa` [12]. Setiap tahap dijelaskan pada bagian berikut.

### 3.1.1 Constant-Q Transform

CQT adalah transformasi waktu-frekuensi yang menggunakan rasio *Q* konstan antara frekuensi pusat dan lebar pita setiap bin. Untuk sinyal diskret *x*[*n*], koefisien CQT pada bin *k* dan *frame* *t* dapat dituliskan secara konseptual sebagai

<table style="border:none;width:100%;margin:6pt 0"><tr><td style="border:none;text-align:center">X[k, t] = (1/N<sub>k</sub>) &Sigma;<sub>n=0</sub><sup>N<sub>k</sub>&minus;1</sup> x[tH + n]&thinsp;w<sub>k</sub>[n]&thinsp;e<sup>&minus;j2&pi;Qn/N<sub>k</sub></sup></td><td style="border:none;text-align:right;width:8%">(1)</td></tr></table>

dengan *H* adalah *hop length*, *w*<sub>k</sub>[*n*] adalah *window* yang panjangnya bergantung pada frekuensi, dan

<table style="border:none;width:100%;margin:6pt 0"><tr><td style="border:none;text-align:center">f<sub>k</sub> = f<sub>min</sub>&thinsp;2<sup>k/B</sup>,&emsp;&emsp;Q = 1/(2<sup>1/B</sup> &minus; 1),&emsp;&emsp;N<sub>k</sub> = &lfloor;Q&thinsp;f<sub>s</sub>/f<sub>k</sub>&rfloor;</td><td style="border:none;text-align:right;width:8%">(2)</td></tr></table>

Pada persamaan di atas, f<sub>min</sub> adalah frekuensi bin terendah, *B* adalah jumlah bin per oktaf, dan f<sub>s</sub> adalah *sampling rate*. Karena f<sub>k</sub> tumbuh secara geometris, CQT memberikan resolusi frekuensi yang lebih baik pada nada rendah dan resolusi waktu yang lebih baik pada nada tinggi. Sifat ini sesuai dengan karakteristik musik, ketika nada rendah membutuhkan jendela analisis yang lebih panjang untuk memisahkan frekuensi yang berdekatan, sedangkan nada tinggi dapat dianalisis dengan jendela yang lebih pendek [1], [2].

Parameter CQT yang digunakan dalam penelitian ini disajikan pada Tabel 5. Nilai f<sub>min</sub> diambil dari nada C1, yaitu sekitar 32,70 Hz. Dengan 12 bin per oktaf dan 84 bin total, CQT mencakup tujuh oktaf, dari C1 hingga B7. *Hop length* 512 sampel menghasilkan 65 *frame* untuk *window* 1,5 detik pada 22.050 Hz.

**Tabel 5:** Parameter ekstraksi fitur Chroma-CQT.

| Parameter | Nilai | Keterangan |
|:----------|:------|:-----------|
| *Sampling rate* (f<sub>s</sub>) | 22.050 Hz | Setelah *resampling* |
| Frekuensi minimum (f<sub>min</sub>) | 32,70 Hz | Nada C1 |
| Bin per oktaf (*B*) | 12 | Satu bin per setengah langkah |
| Jumlah bin | 84 | Tujuh oktaf &times; 12 |
| *Hop length* (*H*) | 512 sampel | Lompatan antar-*frame* |
| Panjang *window* | 1,5 detik | 33.075 sampel |
| Jumlah *frame* (*T*) | 65 | Sama untuk semua berkas |
| Kompresi logaritmik | `log1p(1000 × power)` | Mengangkat nada lemah |
| Normalisasi | L2 | Panjang vektor satu |

### 3.1.2 Power, Kompresi Logaritmik, dan Pelipatan Chroma

CQT menghasilkan matriks kompleks *X* berukuran 84 &times; *T*. Langkah berikutnya adalah menghitung *power*:

<table style="border:none;width:100%;margin:6pt 0"><tr><td style="border:none;text-align:center">P[k, t] = |X[k, t]|<sup>2</sup></td><td style="border:none;text-align:right;width:8%">(3)</td></tr></table>

*Power* kemudian dikompresi secara logaritmik:

<table style="border:none;width:100%;margin:6pt 0"><tr><td style="border:none;text-align:center">L[k, t] = ln(1 + 1000&thinsp;P[k, t])</td><td style="border:none;text-align:right;width:8%">(4)</td></tr></table>

Konstanta 1000 pada Persamaan (4) adalah faktor skala. Fungsinya dapat dipahami dari sifat ln(1 + *x*): untuk *x* yang sangat kecil, ln(1 + *x*) &asymp; *x* (wilayah linier), sedangkan untuk *x* yang besar, ln(1 + *x*) &asymp; ln *x* (wilayah kompresi). Faktor skala tersebut menempatkan *power*, yang nilainya tipikal berada di kisaran 10<sup>&minus;4</sup> sampai 10<sup>&minus;1</sup>, agar rasio antara nada dasar yang kuat (power besar) dan nada ketiga yang lemah (power kecil) menyempit. Komponen kuat yang dikali 1000 masuk ke wilayah logaritmik sehingga tekanannya terbatas, sedangkan komponen lemah tetap di wilayah linier. Efek bersihnya rasio kuat/lemah terkompresi dan nada ketiga tetap memberikan kontribusi relatif terhadap jarak vektor, bukan dominasi salah satu komponen. Tanpa kompresi, nada ketiga akan tenggelam dan kontribusinya terhadap jarak antar-vektor menjadi dapat diabaikan.

Nilai 1000 bukan hasil optimasi terhadap label, melainkan skala heuristik yang umum pada representasi chroma dengan kompresi log [3], [4]. Selain itu, basis logaritma tidak memengaruhi hasil: karena log<sub>10</sub>(1 + *&eta;P*) = ln(1 + *&eta;P*)/ln 10 hanya berbeda faktor konstan, dan faktor konstan tersebut hilang saat normalisasi L2, penggunaan ln melalui `log1p` maupun log<sub>10</sub> menghasilkan vektor fitur yang identik.

Setelah kompresi, 84 bin CQT dilipat menjadi 12 *pitch class*. Bin ke-*k* dipetakan ke *pitch class* *p* = *k* mod 12, dengan urutan *p* = 0 untuk C, *p* = 1 untuk C#, dan seterusnya hingga *p* = 11 untuk B. Pelipatan dilakukan dengan menjumlahkan seluruh bin yang memiliki *pitch class* sama:

<table style="border:none;width:100%;margin:6pt 0"><tr><td style="border:none;text-align:center">c[p, t] = &Sigma;<sub>k : k&thinsp;mod&thinsp;12 = p</sub> L[k, t]</td><td style="border:none;text-align:right;width:8%">(5)</td></tr></table>

Secara matriks, operasi ini setara dengan mengalikan matriks pelipatan 12 &times; 84 dengan matriks *L*. Matriks pelipatan yang digunakan adalah `librosa.filters.cq_to_chroma` dengan *window* kotak; pelipatan ini tidak mencampur energi antar-*pitch class*, tetapi CQT dengan 12 bin/oktaf dan tanpa koreksi penyelarasan dapat masih menampilkan energi di kelas tetangga. Perlu diperhatikan bahwa pada Tabel 7 nada tetangga seperti A# pada akor A dan F pada akor E tinggi, yang kemungkinan berasal dari harmonik spektral dan penyimpangan tuning, bukan dari pelipatan itu sendiri. Hasilnya adalah matriks chroma *c* berukuran 12 &times; 65.

### 3.1.3 Agregasi Temporal dan Normalisasi L2

Karena setiap berkas berisi satu akor, informasi waktu tidak diperlukan untuk membedakan akor. Karena itu, chroma dirata-ratakan sepanjang waktu:

<table style="border:none;width:100%;margin:6pt 0"><tr><td style="border:none;text-align:center">v[p] = (1/T) &Sigma;<sub>t=0</sub><sup>T&minus;1</sup> c[p, t]</td><td style="border:none;text-align:right;width:8%">(6)</td></tr></table>

Hasilnya adalah satu vektor *v* berukuran 12, dengan satu nilai untuk setiap *pitch class*. Vektor ini kemudian dinormalisasi L2:

<table style="border:none;width:100%;margin:6pt 0"><tr><td style="border:none;text-align:center">v&#770;[p] = v[p]/‖v‖<sub>2</sub>,&emsp;&emsp;‖v‖<sub>2</sub> = &radic;(&Sigma;<sub>p=0</sub><sup>11</sup> v[p]<sup>2</sup>)</td><td style="border:none;text-align:right;width:8%">(7)</td></tr></table>

Vektor *v* yang telah dinormalisasi inilah yang menjadi fitur untuk K-Means. Dengan demikian, setiap rekaman direpresentasikan sebagai satu titik di ruang 12 dimensi. Rantai bentuk data dari sinyal mentah hingga matriks fitur dirangkum pada Tabel 6.

**Tabel 6:** Rantai bentuk data dari sinyal audio hingga matriks fitur.

| Tahap | Bentuk data |
|:------|:------------|
| Sinyal audio dimuat | (*N*,) dengan *N* bervariasi |
| Potongan 1,5 detik | (33.075,) |
| CQT kompleks | (84 &times; 65) |
| *Power* *P* = \|*X*\|<sup>2</sup> | (84 &times; 65) |
| Kompresi log *L* | (84 &times; 65) |
| Pelipatan ke *pitch class* | (12 &times; 65) |
| Rata-rata temporal | (12,) |
| Normalisasi L2 | (12,) |
| Gabungan 104 berkas | (104 &times; 12) |

Tabel 7 menampilkan contoh vektor fitur untuk satu berkas dari setiap kelas. Nilai yang ditampilkan adalah nilai chroma setelah normalisasi L2, dibulatkan ke tiga desimal. Setiap baris memiliki 12 nilai yang bersesuaian dengan urutan C, C#, D, D#, E, F, F#, G, G#, A, A#, dan B.

**Tabel 7:** Contoh vektor fitur 12 dimensi, satu berkas per kelas.

| Akor | C | C# | D | D# | E | F | F# | G | G# | A | A# | B |
|:-----|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A  | 0,166 | 0,124 | 0,093 | 0,295 | 0,386 | 0,311 | 0,128 | 0,151 | 0,373 | 0,493 | 0,405 | 0,174 |
| Am | 0,232 | 0,156 | 0,099 | 0,295 | 0,395 | 0,336 | 0,183 | 0,195 | 0,373 | 0,428 | 0,344 | 0,211 |
| D  | 0,061 | 0,351 | 0,488 | 0,350 | 0,086 | 0,143 | 0,224 | 0,199 | 0,298 | 0,440 | 0,329 | 0,062 |
| Dm | 0,114 | 0,406 | 0,496 | 0,370 | 0,146 | 0,216 | 0,168 | 0,065 | 0,277 | 0,411 | 0,296 | 0,073 |
| E  | 0,301 | 0,110 | 0,121 | 0,361 | 0,456 | 0,357 | 0,180 | 0,233 | 0,308 | 0,243 | 0,243 | 0,343 |
| Em | 0,330 | 0,087 | 0,077 | 0,264 | 0,385 | 0,295 | 0,332 | 0,347 | 0,217 | 0,053 | 0,312 | 0,441 |

Pola yang terlihat pada Tabel 7 cukup masuk akal secara musikal. Akor A dan Am didominasi oleh A, dengan E dan G# juga kuat; akor D dan Dm didominasi oleh D dan A; sedangkan akor E dan Em didominasi oleh E dan B. Nada ketiga, yaitu C# untuk A, C untuk Am, F# untuk D, F untuk Dm, G# untuk E, dan G untuk Em, tidak selalu menjadi komponen terbesar. Hal ini wajar karena nada ketiga biasanya hanya dibunyikan pada satu senar, sedangkan nada dasar dan kuint dapat dibunyikan pada beberapa senar atau muncul sebagai harmonik. Meskipun demikian, perbedaan pada nada ketiga tetap terlihat pada vektor lengkap dan menjadi sinyal pembeda antara akor mayor dan minor.

Tabel 8 merangkum tiga *pitch class* dengan nilai rata-rata tertinggi untuk setiap akor. Tabel ini memperlihatkan bahwa nada dasar dan kuint umumnya mendominasi, sedangkan nada ketiga tidak selalu masuk tiga besar. Sebagai contoh, pada akor A, tiga nilai tertinggi adalah A, G#, dan E; C# sebagai nada ketiga berada di bawahnya. Pada akor D, tiga nilai tertinggi adalah D, A, dan C#; F# sebagai nada ketiga juga tidak masuk tiga besar. Fenomena ini menunjukkan bahwa chroma yang diekstraksi tidak sepenuhnya bebas dari pengaruh harmonik dan *bleed* spektral. Namun, selama perbedaan pada nada ketiga masih terukur, K-Means masih dapat memisahkan akor mayor dan minor.

**Tabel 8:** Tiga *pitch class* dominan per akor berdasarkan chroma rata-rata.

| Akor | *Pitch class* dominan (nilai rata-rata) |
|:-----|:----------------------------------------|
| A    | A (0,478); G# (0,394); E (0,388) |
| Am   | A (0,440); E (0,395); G# (0,377) |
| D    | D (0,502); A (0,398); C# (0,379) |
| Dm   | D (0,497); A (0,393); C# (0,385) |
| E    | E (0,452); B (0,374); F (0,363) |
| Em   | B (0,410); E (0,397); G (0,349) |

Pola chroma rata-rata untuk keenam akor memperlihatkan bahwa akor A dan Am memiliki pola yang sangat mirip, demikian pula D dan Dm, serta E dan Em. Kemiripan ini konsisten dengan teori musik: pasangan akor mayor dan minor berbagi nada dasar dan kuint, dan hanya berbeda pada nada ketiga. Perbedaan yang kecil inilah yang harus ditangkap oleh K-Means. Kompresi logaritmik berperan penting untuk memastikan perbedaan tersebut tidak tenggelam oleh dominasi nada dasar.

### 3.1.4 Rasional Pemilihan Parameter

Seluruh parameter pada pipeline ditetapkan atas dasar fungsional, bukan disetel terhadap label. Tabel 9 merangkum alasan setiap parameter dan sifatnya: sebagian berasal dari pengetahuan domain musik yang umum, sebagian merupakan standar praktik, dan sebagian merupakan pilihan heuristik.

**Tabel 9:** Rasional pemilihan parameter pipeline.

| Parameter | Nilai | Rasional |
|:----------|:------|:---------|
| Laju sampling | 22.050 Hz | Standar analisis musik; frekuensi Nyquist 11.025 Hz cukup memuat nada dasar dan harmonik awal gitar akustik |
| *Trim* senyap | `top_db=30` | Menghapus jeda awal dan akhir; ambang 30 dB konvensional untuk batas senyap |
| Deteksi genjrengan | RMS, *frame* 2048, hop 512, *smoothing* 5 titik | Menemukan puncak energi berkelanjutan dan menekan klik tombol rekam yang impulsif |
| *Window* tetap | 1,5 detik | Cukup memuat satu genjrengan penuh; panjang seragam membuat jumlah *frame* sama untuk semua berkas |
| *Hop length* | 512 sampel | Kompromi resolusi waktu dan biaya komputasi; menghasilkan 65 *frame* per *window* |
| f<sub>min</sub> | C1 (32,70 Hz) | Nada gitar terendah pada *tuning* standar adalah E2 (82,41 Hz); C1 dipilih agar seluruh rentang gitar dan harmonik dasarnya tercakup |
| Jumlah bin | 84 = 7 oktaf × 12 | Tujuh oktaf menutupi rentang fundamental gitar plus harmonik yang relevan untuk chroma |
| Kompresi log | `log1p(1000 × power)` | Mengangkat nada ketiga yang lemah; konstanta 1000 adalah skala heuristik yang tidak dioptimalkan terhadap label |
| Normalisasi | L2 | Menghilangkan pengaruh kenyaringan; membuat jarak Euclidean setara dengan jarak kosinus |
| Inisialisasi K-Means | `n_init=20` | Mengurangi sensitivitas inisialisasi; hasil terbaik dipilih |
| *Seed* | `random_state=0` | Reproduksibilitas eksperimen |

Nilai-nilai yang bersifat heuristik, khususnya `top_db=30`, panjang *window*, dan konstanta kompresi, sengaja tidak dioptimalkan terhadap label. Konsekuensinya, laporan ini tidak mengklaim bahwa parameter tersebut merupakan nilai terbaik secara absolut, melainkan nilai yang dapat dipertanggungjawabkan secara fungsional dan konsisten dengan praktik yang lazim.

## 3.2 Pemilihan dan Tuning Algoritma

### 3.2.1 K-Means

K-Means adalah algoritma *clustering* partisi yang bertujuan membagi *n* titik data ke dalam *K* klaster dengan meminimalkan jumlah kuadrat jarak setiap titik ke *centroid* klasternya [13]. Fungsi objektifnya untuk 104 sampel penelitian ini adalah

<table style="border:none;width:100%;margin:6pt 0"><tr><td style="border:none;text-align:center">J = &Sigma;<sub>i=1</sub><sup>104</sup> ‖x<sub>i</sub> &minus; &mu;<sub>c(i)</sub>‖<sup>2</sup></td><td style="border:none;text-align:right;width:8%">(8)</td></tr></table>

dengan *x*<sub>i</sub> adalah vektor chroma 12 dimensi yang telah dinormalisasi L2, *c*(*i*) adalah klaster yang ditetapkan untuk sampel *i*, dan *&mu;*<sub>k</sub> adalah *centroid* klaster ke-*k*. Algoritma Lloyd [18], yang digunakan oleh scikit-learn, bekerja secara iteratif melalui dua langkah: penugasan setiap titik ke klaster dengan *centroid* terdekat, lalu pembaruan setiap *centroid* menjadi rata-rata anggota klasternya. Kedua langkah diulang sampai keanggotaan klaster tidak berubah atau kriteria konvergensi terpenuhi [13], [16].

K-Means relatif sederhana, cepat, dan mudah diinterpretasikan. *Centroid* klaster dapat dibaca sebagai profil chroma rata-rata dari anggota klaster, sehingga hasilnya dapat dijelaskan secara musikal. Namun, K-Means memiliki beberapa keterbatasan: jumlah klaster *K* harus ditentukan terlebih dahulu, algoritma sensitif terhadap inisialisasi, dan model mengasumsikan klaster yang relatif kompak dan berbentuk bola di ruang Euclidean. Untuk mengurangi sensitivitas terhadap inisialisasi, digunakan `n_init=20`, yaitu 20 kali inisialisasi berbeda dengan `k-means++` [18], dan hasil terbaik dipilih berdasarkan *inertia* terkecil. `random_state=0` ditetapkan agar hasil dapat direproduksi. Parameter lain menggunakan nilai default scikit-learn [19], yaitu `max_iter=300` dan `tol=1e-4`. Konfigurasi lengkapnya disajikan pada Tabel 10.

**Tabel 10:** Konfigurasi K-Means.

| Parameter | Nilai | Keterangan |
|:----------|:------|:-----------|
| `n_clusters` | 6 | Jumlah akor yang diuji |
| `init` | `k-means++` | Inisialisasi *centroid* |
| `n_init` | 20 | 20 kali inisialisasi, dipilih terbaik |
| `max_iter` | 300 | Maksimum iterasi per inisialisasi |
| `tol` | 10<sup>&minus;4</sup> | Toleransi konvergensi |
| `random_state` | 0 | Reproduksibilitas |

### 3.2.2 Pemilihan Jumlah Klaster

Jumlah klaster *k* dievaluasi untuk *k* = 2 sampai *k* = 10 menggunakan dua kriteria internal, yaitu *inertia* (metode *elbow*) dan *silhouette score*. *Inertia* adalah nilai fungsi objektif *J* pada solusi akhir; semakin banyak klaster, *inertia* selalu menurun, sehingga titik ketika penurunan mulai melambat sering dianggap sebagai petunjuk jumlah klaster yang wajar. *Silhouette score* mengukur seberapa baik setiap titik berada di klasternya dibandingkan klaster terdekat lain [14]. Untuk titik *i*,

<table style="border:none;width:100%;margin:6pt 0"><tr><td style="border:none;text-align:center">s(i) = (b(i) &minus; a(i)) / max{a(i), b(i)}</td><td style="border:none;text-align:right;width:8%">(9)</td></tr></table>

dengan *a*(*i*) adalah rata-rata jarak ke anggota klaster yang sama dan *b*(*i*) adalah rata-rata jarak ke anggota klaster terdekat lainnya. Nilai *s*(*i*) mendekati 1 berarti titik tersebut jauh dari klaster lain dan dekat dengan anggota klasternya; nilai mendekati 0 berarti titik berada di perbatasan; nilai negatif berarti titik mungkin salah klaster.

Hasil evaluasi *k* disajikan pada Tabel 11. *Inertia* menurun dari 5,2340 pada *k* = 2 menjadi 0,3929 pada *k* = 10. Penurunan terbesar terjadi antara *k* = 2 dan *k* = 3, kemudian melambat. *Silhouette* tertinggi berada pada *k* = 3 (0,6824), diikuti *k* = 4 (0,6728), lalu menurun pada *k* = 5 (0,5648) dan *k* = 6 (0,4787). Dengan demikian, jika hanya menggunakan kriteria internal, *k* = 3 atau *k* = 4 tampak lebih baik daripada *k* = 6.

**Tabel 11:** *Inertia* dan *silhouette score* untuk kandidat *k*.

| *k* | *Inertia* | *Silhouette* |
|----:|----------:|-------------:|
| 2  | 5,2340 | 0,6041 |
| 3  | 1,6117 | 0,6824 |
| 4  | 1,0658 | 0,6728 |
| 5  | 0,8321 | 0,5648 |
| 6  | 0,6993 | 0,4787 |
| 7  | 0,5707 | 0,4894 |
| 8  | 0,4893 | 0,4747 |
| 9  | 0,4305 | 0,4765 |
| 10 | 0,3929 | 0,4198 |

Meskipun demikian, penelitian ini tetap memilih *k* = 6 karena tujuan eksperimen adalah menguji apakah enam jenis akor yang tersedia dapat dipisahkan. Pemilihan *k* = 6 didasarkan pada pengetahuan domain, bukan pada klaim bahwa *k* = 6 adalah nilai *silhouette* optimal. Perlu ditekankan bahwa *silhouette* yang lebih tinggi pada *k* = 3 justru memberikan informasi penting: secara geometri, data cenderung membentuk tiga kelompok besar, yaitu keluarga A (A dan Am), keluarga D (D dan Dm), dan keluarga E (E dan Em). Ketiga keluarga tersebut berbagi nada dasar dan kuint, sehingga jarak antar-anggota dalam satu keluarga lebih kecil daripada jarak antar-keluarga. Ketika *k* = 6, K-Means memecah setiap keluarga menjadi dua klaster berdasarkan nada ketiga. Pemecahan ini relevan secara musikal, tetapi menghasilkan klaster yang lebih rapat dan *silhouette* yang lebih rendah.

### 3.2.3 Hungarian Matching

K-Means menghasilkan nomor klaster yang bersifat arbitrer. Klaster 0 dapat berisi akor A, tetapi dapat juga berisi akor E, tergantung inisialisasi. Agar hasil *clustering* dapat dibandingkan dengan label asli, dilakukan *Hungarian matching* menggunakan `scipy.optimize.linear_sum_assignment` [16]. Pertama, dibentuk matriks kontingensi *C* berukuran 6 &times; 6 yang memuat jumlah sampel berlabel *i* yang jatuh di klaster *j*. Kedua, permutasi *&pi;* dicari untuk memaksimalkan jumlah anggota pada diagonal:

<table style="border:none;width:100%;margin:6pt 0"><tr><td style="border:none;text-align:center">&pi;* = arg&thinsp;max<sub>&pi;</sub> &Sigma;<sub>i=1</sub><sup>6</sup> C<sub>i,&pi;(i)</sub></td><td style="border:none;text-align:right;width:8%">(10)</td></tr></table>

Solusi dihitung dengan `scipy.optimize.linear_sum_assignment` pada matriks biaya negatif, yaitu implementasi metode *assignment* Kuhn [16]; SciPy sendiri [20]. Pemetaan diterapkan sekali pada pipeline seluruh dataset dan dihitung ulang pada subset pembentukan model di setiap iterasi *holdout*.

*Hungarian matching* hanya digunakan untuk keperluan evaluasi. Label per sampel tidak digunakan untuk membentuk klaster atau memilih *centroid*; jumlah klaster ditetapkan dari desain penelitian, yaitu enam akor yang diuji. Dengan kata lain, proses *clustering* tetap *unsupervised*; label baru masuk setelah *clustering* selesai. Perlu dicatat bahwa *matching* menggunakan seluruh label yang tersedia pada data evaluasi, sehingga *accuracy* yang dihasilkan bersifat *post-hoc* dan tidak sepenuhnya setara dengan akurasi model klasifikasi yang dilatih secara terbimbing. Metrik ARI dan NMI tidak memerlukan *matching* karena keduanya invarian terhadap permutasi nomor klaster.

### 3.2.4 Posisi Label dalam Pipeline

Untuk menghindari kesalahpahaman mengenai sifat *unsupervised* penelitian ini, Tabel 12 menegaskan pada tahap mana label akor digunakan dan pada tahap mana label tidak digunakan. Matriks fitur yang menjadi masukan K-Means berisi 104 baris dan 12 kolom; tidak ada kolom label di dalamnya.

**Tabel 12:** Posisi label akor di dalam pipeline.

| Tahap | Label digunakan? | Keterangan |
|:------|:----------------:|:-----------|
| Ekstraksi fitur (CQT &rarr; chroma) | Tidak | Hanya memakai sinyal audio |
| Normalisasi L2 | Tidak | Operasi per-vektor |
| K-Means (*k* = 6) | Tidak | Masukan hanya matriks 104 &times; 12 |
| Penentuan jumlah klaster | Tidak | Ditetapkan dari desain penelitian (enam akor) |
| *Elbow* dan *silhouette* | Tidak | Kriteria internal, tanpa label |
| Pembagian subset *holdout* | Ya (hanya untuk pemisahan) | Stratified menurut label, tanpa memengaruhi *centroid* |
| *Hungarian matching* | Ya | Hanya memetakan nomor klaster ke label |
| *Confusion matrix*, *accuracy*, *purity*, *precision*, *recall*, *F1* | Ya | Evaluasi eksternal pasca-*clustering* |
| ARI dan NMI | Ya (sebagai pembanding) | Dihitung pada nomor klaster mentah; invarian permutasi |

Dengan demikian, sifat *unsupervised* melekat pada tahap pembentukan klaster, sedangkan label hanya berperan pada tahap evaluasi. Klaim bahwa hasil 99,04% adalah ukuran kesesuaian klaster terhadap label, bukan akurasi model klasifikasi yang dilatih dengan label.

## 3.3 Skema Evaluasi

Evaluasi dilakukan pada tiga lapis yang menjawab pertanyaan berbeda, seperti dirangkum pada Tabel 13. Lapis pertama adalah evaluasi internal *clustering* menggunakan *inertia* dan *silhouette score* untuk menilai kualitas struktur klaster tanpa melihat label. Lapis kedua adalah evaluasi eksternal menggunakan label asli untuk mengukur seberapa sesuai klaster dengan kategori akor. Lapis ketiga adalah pemeriksaan kestabilan melalui *Repeated Stratified Holdout*.

**Tabel 13:** Tiga lapis evaluasi dan peran label.

| Lapis | Pertanyaan | Metrik | Label dipakai? |
|:------|:-----------|:-------|:---------------|
| Internal | Apakah partisi rapat dan terpisah secara geometris? | *Inertia* dan *silhouette* untuk *k* = 2 sampai *k* = 10 | Tidak |
| Eksternal | Seberapa sesuai partisi dengan label akor? | *Hungarian matching*, *accuracy* pasca-pemetaan, *purity*, ARI, NMI, *precision*/*recall*/*F1* | Hanya setelah *clustering* |
| Kestabilan | Apakah hasil bertahan pada sampel yang tidak ikut pembentukan model? | *Repeated Stratified Holdout* 30 kali, 72 sampel pembentukan dan 32 sampel evaluasi | Hanya untuk penilaian |

Lapis eksternal menghitung *purity* dan *accuracy* pasca-pemetaan dari matriks kontingensi yang sama. *Purity* mengambil mayoritas label pada setiap klaster:

<table style="border:none;width:100%;margin:6pt 0"><tr><td style="border:none;text-align:center">purity = (1/N) &Sigma;<sub>k=1</sub><sup>6</sup> max<sub>j</sub> C<sub>j,k</sub></td><td style="border:none;text-align:right;width:8%">(11)</td></tr></table>

*Accuracy* pasca-pemetaan mengambil diagonal setelah permutasi *Hungarian*:

<table style="border:none;width:100%;margin:6pt 0"><tr><td style="border:none;text-align:center">accuracy = (1/N) &Sigma;<sub>i=1</sub><sup>6</sup> C<sub>i,&pi;*(i)</sub></td><td style="border:none;text-align:right;width:8%">(12)</td></tr></table>

Pada 104 sampel, nilai ini setara dengan 103/104. ARI dan NMI melengkapi kedua metrik tersebut karena tidak bergantung pada penomoran klaster: ARI membandingkan pasangan sampel yang berada dalam klaster dan kelas yang sama [15]; NMI menormalkan informasi bersama antara partisi dan label [15]. *Precision*, *recall*, dan *F1-score* dihitung per kelas dari matriks yang sudah dipetakan, dengan dukungan 17 atau 18 sampel per kelas. Rata-rata makro dihitung dengan merata-ratakan metrik setiap kelas tanpa mempertimbangkan jumlah sampel, sedangkan rata-rata berbobot memberikan bobot sesuai jumlah sampel per kelas. Kedua rata-rata dilaporkan agar pembaca dapat melihat performa pada kelas minoritas maupun performa keseluruhan.

*Confusion matrix* digunakan untuk melihat pola kesalahan secara rinci. Baris menunjukkan label asli dan kolom menunjukkan label hasil pemetaan. Dari matriks ini dapat diketahui kelas mana yang sering tertukar dan seberapa besar kesalahannya.

Lapis kestabilan memakai `StratifiedShuffleSplit(n_splits=30, test_size=0.3, random_state=0)`, yaitu resampling berulang dalam semangat validasi silang dan *bootstrap* [17]. Setiap iterasi menjalankan `KMeans(n_clusters=6, n_init=20, random_state=seed)` hanya pada subset pembentukan model dengan *seed* 0 sampai 29, menghitung *Hungarian matching* hanya pada subset tersebut, lalu menetapkan 32 sampel evaluasi ke *centroid* terdekat melalui `predict` tanpa *refit*. Prosedur ini bukan pembagian latih-uji terbimbing: tidak ada model yang dilatih pada pasangan fitur-label, dan label tidak memengaruhi letak *centroid*. Istilah yang tepat adalah *holdout* untuk *clustering*, dengan label berfungsi sebagai patokan penilaian setelah penugasan selesai.

Sebagai pemeriksaan tambahan, K-Means *k* = 6 pada seluruh dataset dijalankan ulang dengan *seed* 0, 42, 123, 2024, dan 2025 pada `n_init=20`. Pemeriksaan ini menguji apakah solusi bergantung pada *seed*, bukan apakah model generalisasi. Hasilnya dilaporkan pada Bab 4 bersama *silhouette* per kelas.

<div style="page-break-after: always;"></div>

# Bab 4: Hasil dan Pembahasan

## 4.1 Performa pada Seluruh Dataset

Pipeline utama menjalankan K-Means *k* = 6 pada seluruh 104 sampel, lalu memetakan klaster ke label dengan *Hungarian matching*. Tabel 14 merangkum metrik hasil evaluasi.

**Tabel 14:** Metrik evaluasi utama K-Means *k* = 6 pada seluruh dataset.

| Metrik | Nilai | Interpretasi |
|:-------|------:|:-------------|
| *Accuracy* pasca-pemetaan | 99,04% (103/104) | 103 dari 104 rekaman cocok dengan label |
| *Purity* | 99,04% | Setiap klaster didominasi satu label |
| ARI | 0,976 | Kesepakatan tinggi setelah koreksi acak |
| NMI | 0,979 | Informasi bersama klaster dan label sangat tinggi |

Dari 104 sampel, 103 berada pada klaster yang setelah pemetaan sesuai label aslinya. *Purity* menyamai *accuracy* pasca-pemetaan karena setiap klaster didominasi satu kelas dan jumlah klaster sama dengan jumlah kelas. ARI sebesar 0,976 dan NMI sebesar 0,979 menunjukkan bahwa partisi hampir identik dengan pengelompokan menurut label, dengan sisa ketidakcocokan terpusat pada satu sampel. Karena ARI dan NMI dihitung pada nomor klaster mentah, keduanya tidak bergantung pada *Hungarian matching* dan memberikan konfirmasi independen bahwa struktur klaster memang sejalan dengan struktur label.

Tabel 15 merinci *precision*, *recall*, dan *F1-score* per kelas. Lima dari enam kelas memperoleh nilai 1,0000 pada ketiga metrik. Kelas D memiliki *recall* 0,9412 karena satu dari 17 rekaman D diprediksi sebagai Dm. Kelas Dm memiliki *precision* 0,9474 karena menerima satu tambahan rekaman dari kelas D, sehingga total prediksi Dm menjadi 19, sementara yang benar 18. *F1-score* kelas D adalah 0,9697 dan kelas Dm adalah 0,9730. Kelas lain, yaitu A, Am, E, dan Em, tidak memiliki kesalahan.

**Tabel 15:** *Precision*, *recall*, dan *F1-score* per kelas.

| Kelas | *Precision* | *Recall* | *F1-score* | Jumlah sampel |
|:------|------------:|---------:|-----------:|--------------:|
| A     | 1,0000 | 1,0000 | 1,0000 | 17 |
| Am    | 1,0000 | 1,0000 | 1,0000 | 18 |
| D     | 1,0000 | 0,9412 (16/17) | 0,9697 | 17 |
| Dm    | 0,9474 (18/19) | 1,0000 | 0,9730 | 18 |
| E     | 1,0000 | 1,0000 | 1,0000 | 17 |
| Em    | 1,0000 | 1,0000 | 1,0000 | 17 |

Rata-rata makro dan berbobot pada Tabel 16 hampir sama karena jumlah sampel per kelas hampir seragam. Nilai *macro precision* 0,9912, *macro recall* 0,9902, dan *macro F1* 0,9904; nilai *weighted precision* 0,9909, *weighted recall* 0,9904, dan *weighted F1* 0,9904. *Weighted precision* lebih rendah daripada *macro precision* karena kelas Dm berukuran 18 berkas, lebih besar daripada kelas lain, dan membawa *precision* 0,9474; bobot kelas tersebut menarik rata-rata ke bawah. *Weighted recall* sedikit lebih tinggi karena kelas D yang menanggung kesalahan berukuran 17 berkas, lebih kecil daripada Dm.

**Tabel 16:** Rata-rata metrik per kelas.

| Rata-rata | *Precision* | *Recall* | *F1-score* | Jumlah sampel |
|:----------|------------:|---------:|-----------:|--------------:|
| *Macro*   | 0,9912 | 0,9902 | 0,9904 | 104 |
| *Weighted*| 0,9909 | 0,9904 | 0,9904 | 104 |

Tingginya nilai metrik pada dataset ini perlu ditafsirkan dengan hati-hati. Dataset relatif kecil, homogen, dan direkam dalam satu sesi dengan satu instrumen. Selain itu, evaluasi dilakukan pada data yang sama yang digunakan untuk membentuk klaster. Karena itu, angka 99,04% bukan klaim bahwa metode ini akan mencapai akurasi yang sama pada rekaman gitar lain, melainkan bukti bahwa pada dataset ini struktur Chroma-CQT cukup jelas untuk dipisahkan oleh K-Means.

## 4.2 Analisis Performa dan Confusion Matrix

Tabel 17 menampilkan *confusion matrix* hasil K-Means setelah *Hungarian matching*. Baris menunjukkan label asli, sedangkan kolom menunjukkan klaster hasil. Hampir seluruh sel di luar diagonal bernilai nol. Satu-satunya kesalahan adalah satu rekaman berlabel D yang masuk ke klaster Dm.

**Tabel 17:** *Confusion matrix* K-Means *k* = 6 setelah *Hungarian matching*.

| Label asli | A | Am | D | Dm | E | Em |
|:---------------------|---:|---:|---:|---:|---:|---:|
| A  | 17 | 0 | 0 | 0 | 0 | 0 |
| Am | 0 | 18 | 0 | 0 | 0 | 0 |
| D  | 0 | 0 | 16 | 1 | 0 | 0 |
| Dm | 0 | 0 | 0 | 18 | 0 | 0 |
| E  | 0 | 0 | 0 | 0 | 17 | 0 |
| Em | 0 | 0 | 0 | 0 | 0 | 17 |

Ukuran klaster setelah pemetaan adalah 17 untuk A, 18 untuk Am, 16 untuk D, 19 untuk Dm, 17 untuk E, dan 17 untuk Em. Perbedaan dari ukuran kelas asli hanya terjadi pada D dan Dm: klaster D kehilangan satu anggota, sedangkan klaster Dm menerima satu anggota tambahan. Tidak ada klaster yang kolaps atau menyerap seluruh kelas lain. Dengan demikian, kesalahan yang terjadi bersifat lokal dan tidak menggagalkan struktur *clustering*.

Rekaman yang salah adalah `5 Okt 00.12(2).wav` dengan label asli D. Vektor fiturnya memiliki nilai tertinggi pada D (0,554), diikuti D# (0,422), C# (0,416), A (0,396), dan A# (0,285). Nada ketiga D mayor adalah F#, sedangkan nada ketiga D minor adalah F. Pada rekaman ini, nilai F# hanya 0,075 dan nilai F hanya 0,070. Keduanya sangat lemah sehingga sinyal pembeda antara D dan Dm hampir tidak ada; nilai F# (0,075) yang sedikit lebih tinggi daripada F (0,070) pun tidak otomatis mengarah ke Dm, sehingga keputusan jatuhnya ke Dm paling konsisten dibaca sebagai keputusan batas pada ruang vektor. Sebagai perbandingan, template D memiliki F# 0,224 dan F 0,146, sedangkan template Dm memiliki F 0,229 dan F# 0,183.

Kesalahan D &rarr; Dm dapat dijelaskan dari sifat representasi chroma. Chroma membuang informasi oktaf dan *voicing*, sehingga perbedaan D dan Dm hanya tersisa pada F# versus F. Ketika salah satu atau kedua nada tersebut lemah, vektor menjadi hampir identik. Kompresi logaritmik membantu mengangkat nada lemah, tetapi tidak dapat menciptakan informasi yang tidak ada. Jika rekaman ini memang memiliki F# yang sangat pelan atau F yang muncul sebagai harmonik, maka vektornya akan lebih dekat ke Dm. Sebagai hipotesis, nilai tinggi pada D# (0,422) dan C# (0,416) yang tidak biasa pada vektor ini kemungkinan terkait dengan penyimpangan tuning atau sisa *bleed* antar-*pitch class* (verifikasi tambahan dengan `librosa.estimate_tuning` dapat menguji hipotesis penyimpangan tuning, tetapi tidak mengubah fakta bahwa sinyal pembeda D/Dm pada rekaman ini paling lemah). Dalam kasus ini, label asli tetap D, tetapi sinyal akustiknya ambigu — contoh keterbatasan representasi chroma yang perlu diperhatikan.

*Silhouette* per kelas mendukung pembacaan yang sama, seperti disajikan pada Tabel 18. Tidak ada sampel dengan *silhouette* negatif. Sampel dengan *silhouette* minimum 0,0425 berada di kelas D, sedangkan Dm memiliki rata-rata terendah sebesar 0,3439; kedua kelas ini terlibat dalam satu-satunya kesalahan. Sebaliknya, E dan Em memiliki rata-rata tertinggi, 0,5821 dan 0,6092, sehingga partisinya paling terpisah secara geometris.

**Tabel 18:** *Silhouette* per kelas pada *k* = 6 dengan `random_state=0`.

| Kelas | Rata-rata | Min | Maks | n |
|:------|---:|---:|---:|---:|
| A | 0,3918 | 0,1973 | 0,5049 | 17 |
| Am | 0,5236 | 0,1219 | 0,6399 | 18 |
| D | 0,4269 | 0,0425 | 0,5657 | 17 |
| Dm | 0,3439 | 0,1218 | 0,4426 | 18 |
| E | 0,5821 | 0,3543 | 0,6898 | 17 |
| Em | 0,6092 | 0,5044 | 0,6815 | 17 |
| Semua | 0,4787 | 0,0425 | 0,6898 | 104 |

Pola ini konsisten dengan keterbatasan chroma yang membuang informasi oktaf: pasangan akor yang berbagi dua dari tiga nada paling rentan tertukar. Sampel D yang salah berada di daerah batas antara klaster D dan Dm, sementara pasangan yang jarak antar-anggotanya lebih besar, yaitu E dan Em, tidak menghasilkan kesalahan.

## 4.3 Pemilihan Jumlah Klaster dan Ablasi Kompresi Log

Sebagai pendukung pemilihan di bagian ini, dilakukan dua eksperimen pembanding yang hasilnya diringkas pada Tabel 19 dan Tabel 20. Eksperimen pertama membandingkan jumlah klaster dengan metrik eksternal yang dipetakan ke label untuk *k* = 2 sampai *k* = 6; yang kedua menguji ablasi kompresi logaritmik dan sensitivitas konstanta &eta; dengan ekstraksi fitur yang diulang dan pengelompokan K-Means *k* = 6 yang sama. Kedua eksperimen tetap *unsupervised*: label hanya dipakai pada tahap evaluasi setelah *Hungarian matching*.

**Tabel 19:** Metrik eksternal dan internal untuk *k* = 2 sampai *k* = 6.

| *k* | *Silhouette* (internal) | *Accuracy* | *Purity* | ARI | NMI |
|----:|------------------------|---------:|----------:|----:|----:|
| 2 | 0,604 | 0,346 | 0,346 | 0,268 | 0,526 |
| 3 | 0,682 | 0,510 | 0,510 | 0,559 | 0,760 |
| 4 | 0,673 | 0,673 | 0,673 | 0,669 | 0,850 |
| 5 | 0,565 | 0,827 | 0,827 | 0,793 | 0,908 |
| 6 | 0,479 | 0,990 | 0,990 | 0,976 | 0,979 |

Tabel 19 memperlihatkan arah berlawanan antara metrik internal dan eksternal. *Silhouette* memuncak pada *k* = 3, tetapi *accuracy* eksternal pada *k* = 3 hanya 0,510 karena tiga klaster hanya dapat dipetakan ke tiga dari enam label. Baru pada *k* = 6 seluruh metrik eksternal melonjak ke kisaran 0,98-0,99. Pembandingan ini membuktikan secara kuantitatif bahwa *k* = 6 adalah pilihan yang tepat untuk pertanyaan penelitian tentang enam akor.

**Tabel 20:** Ablasi kompresi logaritmik dan sensitivitas konstanta *&eta;*.

| Varian fitur | *Accuracy* | ARI | NMI |
|:-------------|----------:|----:|----:|
| *Power* linier (tanpa log) | 0,683 | 0,612 | 0,787 |
| Magnitudo linier (tanpa log) | 0,740 | 0,704 | 0,845 |
| ln(1 + 10*P*) | 0,740 | 0,704 | 0,845 |
| ln(1 + 30*P*) | 0,760 | 0,743 | 0,879 |
| ln(1 + 100*P*) | 0,721 | 0,701 | 0,852 |
| ln(1 + 300*P*) | 0,990 | 0,976 | 0,979 |
| ln(1 + 1000*P*) | 0,990 | 0,976 | 0,979 |
| ln(1 + 3000*P*) | 0,990 | 0,976 | 0,979 |
| ln(1 + 10000*P*) | 0,990 | 0,976 | 0,979 |
| ln(1 + 30000*P*) | 0,990 | 0,976 | 0,979 |
| log<sub>10</sub>(1 + 1000*P*) | 0,990 | 0,976 | 0,979 |

Tabel 20 menunjukkan tiga hal. Pertama, kompresi logaritmik esensial: tanpa kompresi *accuracy* hanya 0,683-0,740, sedangkan dengan kompresi naik menjadi 0,990. Kedua, nilai *&eta;* tidak perlu disetel presisi: untuk *&eta;* &le; 100 kompresi belum aktif, sedangkan mulai *&eta;* = 300 hasil melonjak ke 0,990 dan tetap konstan hingga 30000. Nilai 1000 berada di tengah plateau yang stabil, bukan pada titik optimum yang disetel khusus. Ketiga, basis logaritma tidak berpengaruh karena hanya berbeda faktor konstan yang hilang pada normalisasi L2. Parameter yang ditetapkan secara fungsional seperti `top_db=30`, panjang *window*, dan konstanta kompresi sengaja tidak dioptimalkan terhadap label; ablasi ini adalah pembenaran empiris bahwa parameter tersebut berada pada plateau stabil, bukan hasil penyetelan sempit terhadap label.

*Trade-off* antara kriteria internal dan tujuan domain tampak pada Tabel 11. *Silhouette* tertinggi berada di *k* = 3 sebesar 0,6824, bukan di *k* = 6 sebesar 0,4787, dengan selisih &minus;0,2037. *Inertia* turun monoton dari 5,2340 pada *k* = 2 menjadi 0,3929 pada *k* = 10, pola yang diharapkan karena penambahan *centroid* selalu memperkecil jarak kuadrat. Kurva ini menunjukkan bahwa secara geometris data paling terpisah menjadi tiga kelompok. Dengan hanya tiga *centroid*, K-Means tidak dapat menyediakan enam klaster untuk enam akor, sehingga *k* = 3 tidak memenuhi tujuan eksperimen meskipun skor internalnya lebih tinggi. Pemilihan *k* = 6 tetap dipertahankan karena alasan domain, dan laporan mencatat biayanya: *silhouette* 0,4787 dan selisih &minus;0,2037 terhadap *k* = 3.

Gambar 1 menampilkan kurva *elbow* dan *silhouette* untuk *k* = 2 sampai *k* = 10, dengan *k* = 3 dan *k* = 6 ditandai. Kurva *inertia* memperlihatkan penurunan tajam dari *k* = 2 ke *k* = 4, lalu melandai; kurva *silhouette* memuncak di *k* = 3 sebesar 0,6824 dan turun ke 0,4787 di *k* = 6. Penandaan kedua titik memudahkan pembaca melihat bahwa pilihan *k* = 6 berasal dari enam akor yang diuji, bukan dari puncak *silhouette*.

![Kurva elbow dan silhouette untuk k = 2 sampai 10; k = 3 dan k = 6 ditandai.](figures/gambar_4_1_elbow_silhouette.png)

**Gambar 1:** Kurva *elbow* dan *silhouette* *k* = 2 sampai *k* = 10; *k* = 3 dan *k* = 6 ditandai.

Interpretasi yang paling masuk akal adalah bahwa data memiliki tiga kelompok makro yang kuat, yaitu keluarga A, keluarga D, dan keluarga E, dan pemecahan lebih lanjut menjadi enam klaster menghasilkan subklaster yang berdekatan. Temuan ini tidak mengurangi relevansi pemilihan *k* = 6, tetapi menjelaskan mengapa *silhouette* pada *k* = 6 lebih rendah daripada *k* = 3.

## 4.4 Kestabilan Hasil: Seed dan Holdout

Pemeriksaan *seed* memperkuat temuan bahwa solusi K-Means *k* = 6 stabil secara algoritmik. Pada *seed* 0, 42, 123, 2024, dan 2025 dengan `n_init=20`, *inertia* identik sebesar 0,6993. *Accuracy* pasca-pemetaan 0,9904, *purity* 0,9904, ARI 0,9762, dan NMI 0,9793 juga sama untuk semua *seed*, dengan selisih di bawah 10<sup>&minus;15</sup> pada *seed* 123 dan 2024. ARI antar-*seed* mencapai 1,000000, dan yang bergeser hanya penomoran klaster karena pemetaan *Hungarian* berbeda per *seed*. Stabilitas ini berlaku untuk partisi pada seluruh dataset; ia tidak menghapus variasi *holdout*, karena *holdout* mengubah komposisi data pembentukan model, bukan hanya *seed* inisialisasi.

Gambar 2 menampilkan ARI lintas *seed*. Nilainya konstan pada 1,000000 antar-*seed* untuk partisi pada seluruh dataset (sumbu y 0,94-1,02 dipilih agar nilai konstan 0,9762 terbaca; semua 5 batang identik dan garis putus-putus adalah rata-ratanya), sehingga garis datar pada gambar tersebut mencerminkan stabilitas partisi, bukan stabilitas hasil *holdout*.

![ARI lintas seed pada K-Means k = 6 yang dijalankan pada seluruh dataset.](figures/gambar_4_2_stabilitas_ari.png)

**Gambar 2:** ARI konstan lintas *seed* pada K-Means *k* = 6 yang dijalankan pada seluruh dataset.

Hasil *holdout* pada Tabel 21 berasal dari 30 iterasi *Repeated Stratified Holdout*. Setiap iterasi membentuk model pada 72 sampel dan mengevaluasi 32 sampel tanpa *refit*. *Accuracy* pasca-pemetaan turun dari 99,04% pada 104 sampel menjadi 0,8656 ± 0,1274 pada 32 sampel evaluasi, dengan minimum 0,6562. Simpangan baku 0,1274 masih sebanding dengan metrik lain seperti ARI 0,1308 dan F1 makro 0,1319, tetapi jauh lebih besar daripada NMI 0,0532, sehingga ketidakstabilan paling terasa pada penempatan sampel per kelas, sedangkan struktur informasional (NMI) relatif stabil. Karena pembagian bersifat *stratified* dengan 12 sampel pembentukan dan 5 atau 6 sampel evaluasi per kelas, variasi tersebut tidak berasal dari pergeseran proporsi kelas. Sumbernya adalah perbedaan tingkat kesulitan sampel yang masuk ke subset evaluasi (tanpa mereplikasi confusion matrix untuk tiap iterasi *holdout*, atrirbusi yang pasti pada pasangan kelas tertentu tidak dapat ditegakkan; yang dapat ditegakkan adalah variasi tersebut tidak berasal dari pergeseran proporsi kelas).

**Tabel 21:** Ringkasan 30 iterasi *Repeated Stratified Holdout* (rata-rata ± simpangan baku | min | maks).

| Metrik | Rata-rata ± simpangan baku | Min | Maks |
|:-------|---:|---:|---:|
| *Accuracy* pasca-pemetaan | 0,8656 ± 0,1274 | 0,6562 | 1,0000 |
| *Purity* | 0,9042 ± 0,0833 | 0,7812 | 1,0000 |
| ARI | 0,8302 ± 0,1308 | 0,6231 | 1,0000 |
| NMI | 0,9248 ± 0,0532 | 0,8336 | 1,0000 |
| *Precision* makro | 0,8662 ± 0,1282 | 0,6758 | 1,0000 |
| *Recall* makro | 0,8765 ± 0,1153 | 0,6833 | 1,0000 |
| *F1* makro | 0,8598 ± 0,1319 | 0,6534 | 1,0000 |

NMI *holdout* 0,9248 ± 0,0532 lebih tinggi daripada *accuracy* pasca-pemetaan 0,8656 ± 0,1274. NMI mengukur asosiasi antara partisi dan label tanpa memerlukan pemetaan satu-ke-satu, sedangkan *accuracy* pasca-pemetaan menuntut setiap klaster menerima satu label global; satu klaster yang menampung sampel dari dua kelas menurunkan *accuracy* pasca-pemetaan tanpa menurunkan NMI secara sebanding. Efek ini tidak terlihat pada pipeline seluruh dataset karena pemetaan dihitung dari seluruh 104 sampel, termasuk sampel yang kemudian dinilai. Perbedaan inilah yang membuat angka pada seluruh dataset bersifat optimistis dan angka *holdout* lebih jujur sebagai gambaran generalisasi pada *n* = 104.

<div style="page-break-after: always;"></div>

# Bab 5: Kesimpulan dan Saran

## 5.1 Kesimpulan

1. Pipeline berhasil mengubah 104 berkas WAV 48 kHz stereo menjadi matriks fitur 104 &times; 12. Berkas CSV yang disimpan memiliki 15 kolom (tiga kolom identitas ditambah 12 fitur *pitch class*); yang menjadi masukan K-Means hanya 12 kolom fitur tersebut.
2. K-Means *k* = 6 pada seluruh 104 sampel menghasilkan *accuracy* pasca-pemetaan 99,04% (103/104), *purity* 99,04%, ARI 0,976, dan NMI 0,979 setelah *Hungarian matching*.
3. Satu-satunya kesalahan adalah satu berkas berlabel D yang dipetakan ke Dm, yaitu `5 Okt 00.12(2).wav`; akibatnya *recall* D menjadi 0,9412 (16/17) dan *precision* Dm menjadi 0,9474 (18/19), sementara empat kelas lain tetap 1,0000.
4. *Repeated Stratified Holdout* 30 kali menurunkan *accuracy* pasca-pemetaan menjadi 0,8656 ± 0,1274 dengan rentang 0,6562 sampai 1,0000; generalisasi pada *n* = 104 belum stabil, dan angka pada seluruh dataset tidak boleh dipakai sebagai klaim performa di luar dataset.
5. *Silhouette* tertinggi berada di *k* = 3 sebesar 0,6824, bukan di *k* = 6 sebesar 0,4787, dengan selisih &minus;0,2037; *k* = 6 dipilih karena enam akor yang diuji, dan partisi pada seluruh dataset tetap identik hingga permutasi label pada lima *seed* dengan ARI antar-*seed* 1,000000.

## 5.2 Saran Pengembangan

1. **Menambah keragaman perekaman, bukan hanya jumlah berkas.** Dataset saat ini terdiri atas 104 rekaman dengan satu konfigurasi. Menambah pemain, gitar, mikrofon, dan ruang yang berbeda akan menguji klaim generalisasi yang saat ini belum didukung.
2. **Memperluas kosakata akor.** Enam kelas yang ada belum mencakup akor ketujuh, *sus*, *diminished*, dan *augmented*. Penambahan ini akan menguji apakah chroma 12 dimensi masih memadai ketika dua akor berbagi lebih dari dua *pitch class*.
3. **Membandingkan dengan GMM dan *hierarchical clustering*.** K-Means memaksa klaster berbentuk bola dan jumlah klaster tetap. GMM memberi model probabilistik dengan kovarians penuh, sedangkan *hierarchical clustering* tidak menuntut *k* sejak awal; keduanya dapat menunjukkan apakah *silhouette* rendah di *k* = 6 berasal dari bentuk klaster atau dari representasi fitur.
4. **Menguji representasi chroma alternatif dan fusi fitur.** Chroma STFT, CENS, dan HPCP dapat dibandingkan dengan Chroma-CQT, lalu fusi dengan MFCC diuji untuk menangkap informasi timbral yang dibuang chroma; pipeline saat ini tidak memakai MFCC maupun ketiga representasi tersebut. Pengujian ini menyasar kesalahan D ke Dm yang muncul karena F# dan F hanya berbeda satu semiton.
5. **Menghitung kestabilan dan keyakinan per sampel.** *Bootstrap* pada *centroid*, *silhouette* per sampel, dan entropi penugasan akan memberi ukuran ketidakpastian di luar 30 iterasi *holdout*, sekaligus melengkapi pemeriksaan lima *seed* yang hanya menguji inisialisasi, bukan komposisi data.

<div style="page-break-after: always;"></div>

# Daftar Pustaka

[1] J. C. Brown, "Calculation of a constant-Q spectral transform," *J. Acoust. Soc. Am.*, vol. 89, no. 1, pp. 425–434, 1991, doi: 10.1121/1.400476.

[2] C. Schorkhuber and A. Klapuri, "Constant-Q transform toolbox for music processing," in *Proc. Sound and Music Computing Conference*, 2010.

[3] N. Jiang, P. Grosche, V. Konz, and M. Muller, "Analyzing chroma feature types for automated chord recognition," in *Proc. 42nd AES International Conference*, 2011.

[4] M. Muller and S. Ewert, "Chroma toolbox: MATLAB implementations for efficient computation of chroma features," in *Proc. ISMIR*, pp. 215–220, 2011.

[5] T. Bertin-Mahieux, R. J. Weiss, and D. P. W. Ellis, "Clustering beat-chroma patterns in a large music database," in *Proc. ISMIR*, 2010.

[6] Y. Liu, Y. Wang, A. Shenoy, W.-H. Tsai, and L. Cai, "Clustering music recordings by their keys," in *Proc. ISMIR*, pp. 319–324, 2008.

[7] M. A. Kaliakatsos-Papakostas, A. Zacharakis, D. Tsougras, and E. Cambouropoulos, "A clustering strategy for the key segmentation of musical audio," *Computer Music Journal*, vol. 37, no. 1, pp. 52–69, 2013, doi: 10.1162/COMJ_a_00168.

[8] A. M. Stark and M. D. Plumbley, "Real-time chord recognition for live performance," in *Proc. ICMC*, pp. 85–88, 2009.

[9] A. Hrybyk and Y. Kim, "Combined audio and video analysis for guitar chord identification," in *Proc. ISMIR*, pp. 159–164, 2010.

[10] G. Byambatsogt, L. Choimaa, and G. Koutaki, "Guitar chord sensing and recognition using multi-task learning and physical data augmentation with robotics," *Sensors*, vol. 20, no. 21, p. 6077, 2020, doi: 10.3390/s20216077.

[11] J. Pauwels, K. O'Hanlon, E. Gómez, and M. B. Sandler, "20 years of automatic chord recognition from audio," in *Proc. ISMIR*, pp. 54–63, 2019.

[12] B. McFee, C. Raffel, D. Liang, D. P. W. Ellis, M. McVicar, E. Battenberg, and O. Nieto, "librosa: Audio and music signal analysis in Python," in *Proc. 14th Python in Science Conference (SciPy)*, 2015.

[13] J. MacQueen, "Some methods for classification and analysis of multivariate observations," in *Proc. 5th Berkeley Symp. on Mathematical Statistics and Probability*, vol. 1, Berkeley, CA, USA: Univ. of California Press, 1967, pp. 281–297.

[14] P. J. Rousseeuw, "Silhouettes: A graphical aid to the interpretation and validation of cluster analysis," *J. Comput. Appl. Math.*, vol. 20, pp. 53–65, Nov. 1987, doi: 10.1016/0377-0427(87)90125-7.

[15] N. X. Vinh, J. Epps, and J. Bailey, "Information theoretic measures for clusterings comparison: Variants, properties, normalization and correction for chance," *J. Mach. Learn. Res.*, vol. 11, pp. 2837–2854, 2010.

[16] H. W. Kuhn, "The Hungarian method for the assignment problem," *Naval Research Logistics Quarterly*, vol. 2, no. 1–2, pp. 83–97, Mar. 1955, doi: 10.1002/nav.3800020109.

[17] R. Kohavi, "A study of cross-validation and bootstrap for accuracy estimation and model selection," in *Proc. 14th Int. Joint Conf. on Artificial Intelligence (IJCAI)*, vol. 2, Montréal, QC, Canada, 1995, pp. 1137–1144.

[18] S. P. Lloyd, "Least squares quantization in PCM," *IEEE Trans. Inf. Theory*, vol. 28, no. 2, pp. 129–137, Mar. 1982, doi: 10.1109/TIT.1982.1056489.

[19] D. Arthur and S. Vassilvitskii, "k-means++: The advantages of careful seeding," in *Proc. 18th Annu. ACM-SIAM Symp. Discrete Algorithms (SODA)*, 2007, pp. 1027–1035.

[20] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *J. Mach. Learn. Res.*, vol. 12, pp. 2825–2830, 2011.

[21] P. Virtanen et al., "SciPy 1.0: Fundamental algorithms for scientific computing in Python," *Nature Methods*, vol. 17, no. 3, pp. 261–272, Mar. 2020, doi: 10.1038/s41592-019-0686-2.

<div style="page-break-after: always;"></div>

# Lampiran

## A. Repository dan Cara Menjalankan

Repositori git belum tersedia pada saat laporan ini disusun. Kode, data hasil, dan log eksekusi tersedia pada workspace berikut.

- Workspace: direktori kerja laporan (path lokal, diserahkan bersama repositori)
- Script pemeriksaan data: `scripts/check_data.py`
- Script ekstraksi fitur: `scripts/extract_features.py`
- Script *clustering*: `scripts/cluster_kmeans.py`
- Script figur tambahan: `scripts/make_laporan_figures.py`
- Script pembandingan jumlah klaster: `scripts/uji_k_penuh.py` (dasar Tabel 19)
- Script ablasi kompresi log: `scripts/uji_variasi_log.py` (dasar Tabel 20)
- Script holdout: `scripts/holdout_clustering.py` (Repeated Stratified Holdout 30 kali, dasar Tabel 21)
- Script presisi/recall/F1: `scripts/hitung_prf1.py` (dasar Tabel 15-16)
- Script stabilitas seed: `scripts/stabilitas_kmeans.py` (dasar Gambar 2 dan pemeriksaan 4.4)
- Hasil fitur: `hasil/features.csv`
- Hasil *clustering*: `hasil/cluster_results.csv`
- Metrik: `hasil/cluster_metrics.csv`, `hasil/cluster_metrics_k.csv`
- Metrik pembanding antar-*k*: `hasil/metrik_antar_k.csv`
- Ablasi kompresi log: `hasil/ablasi_log.csv`
- *Confusion matrix*: `hasil/confusion_matrix.csv`
- Figur: `hasil/figures/`
- Log lengkap: `hasil/dokumen/laporan/execution_log.txt`

**Tautan repository/Colab:** **[ISI LINK REPOSITORY ATAU GOOGLE COLAB]**

Perintah reproduksi dijalankan dari folder `peper`:

```bash
.venv/bin/python scripts/check_data.py
.venv/bin/python scripts/extract_features.py
.venv/bin/python scripts/cluster_kmeans.py
.venv/bin/python scripts/make_laporan_figures.py
.venv/bin/python scripts/uji_k_penuh.py
.venv/bin/python scripts/uji_variasi_log.py
.venv/bin/python scripts/holdout_clustering.py
.venv/bin/python scripts/hitung_prf1.py
.venv/bin/python scripts/stabilitas_kmeans.py
```

## B. Execution Log

Log berikut merupakan ringkasan keluaran aktual dari eksekusi pipeline. Log lengkap tersedia pada `hasil/dokumen/laporan/execution_log.txt`.

```text
$ .venv/bin/python scripts/check_data.py
Total file: 104
Jumlah per kelas: a=17, am=18, d=17, dm=18, e=17, em=17
clipped=0; sr=48000; channels=2; durasi=3.68-7.36 s

$ .venv/bin/python scripts/extract_features.py
Matriks fitur: 104 baris x 15 kolom
(chord + file + rec_id + 12 pitch class)
n_frames=65 untuk 104/104 berkas
Tersimpan: features.csv, templates.csv, extraction_info.csv

$ .venv/bin/python scripts/cluster_kmeans.py
k= 2  inertia=5.234  silhouette=0.604
k= 3  inertia=1.612  silhouette=0.682
k= 4  inertia=1.066  silhouette=0.673
k= 5  inertia=0.832  silhouette=0.565
k= 6  inertia=0.699  silhouette=0.479
k= 7  inertia=0.571  silhouette=0.489
k= 8  inertia=0.489  silhouette=0.475
k= 9  inertia=0.431  silhouette=0.477
k=10  inertia=0.393  silhouette=0.420

accuracy=0.990  purity=0.990
ARI=0.976     NMI=0.979

Confusion matrix (baris=asli, kolom=klaster):
     a  am   d  dm   e  em
a   17   0   0   0   0   0
am   0  18   0   0   0   0
d    0   0  16   1   0   0
dm   0   0   0  18   0   0
e    0   0   0   0  17   0
em   0   0   0   0   0  17

Ukuran klaster: 17, 18, 16, 19, 17, 17
Hasil per file tersimpan di cluster_results.csv
```

Tiga program evaluasi tambahan dijalankan setelah pipeline utama. Program perhitungan *precision*/*recall*/*F1* mencatat 103 berkas benar dan satu berkas salah dari 104 sampel, dengan satu kesalahan pada berkas `5 Okt 00.12(2).wav` berlabel D yang dipetakan ke Dm. Program *holdout* menjalankan *Repeated Stratified Holdout* 30 kali dengan `test_size=0.3` dan *seed* 0 sampai 29. Program stabilitas menjalankan ulang K-Means pada lima *seed* dan menghitung *silhouette* per kelas, dengan *inertia* yang identik lintas *seed*.

## C. Daftar File Hasil

**Tabel 22:** Daftar berkas hasil dan isinya.

| Berkas | Isi |
|:-------|:----|
| `scripts/check_data.py` | Pemeriksaan 104 berkas: durasi, *sampling rate*, kanal, puncak, *clipping* |
| `scripts/extract_features.py` | Ekstraksi CQT &rarr; chroma &rarr; vektor 12 dimensi |
| `scripts/cluster_kmeans.py` | K-Means, *elbow*, *silhouette*, evaluasi, PCA |
| `scripts/make_laporan_figures.py` | Figur tambahan untuk laporan |
| `scripts/uji_k_penuh.py` | Pembandingan metrik eksternal untuk *k* = 2 sampai *k* = 6 |
| `scripts/uji_variasi_log.py` | Ablasi kompresi log dan sensitivitas konstanta *&eta;* |
| `hasil/data_check.csv` | Ringkasan pemeriksaan data per berkas |
| `hasil/features.csv` | Matriks fitur 104 &times; 15 (label, berkas, ID, 12 fitur) |
| `hasil/templates.csv` | Chroma rata-rata per akor 6 &times; 12 |
| `hasil/extraction_info.csv` | Informasi *timing* dan jumlah *frame* per berkas |
| `hasil/segments/` | 104 potongan 1,5 detik dalam format WAV |
| `hasil/tahapan/` | Hasil setiap tahap ekstraksi per rekaman |
| `hasil/cluster_metrics.csv` | *Accuracy*, *purity*, ARI, NMI |
| `hasil/cluster_metrics_k.csv` | *Inertia* dan *silhouette* untuk *k* = 2 sampai *k* = 10 |
| `hasil/metrik_antar_k.csv` | Metrik eksternal dan internal untuk *k* = 2 sampai *k* = 6 |
| `hasil/ablasie_log.csv` | Hasil ablasi kompresi logaritmik |
| `hasil/cluster_results.csv` | Hasil klaster dan prediksi per berkas |
| `hasil/confusion_matrix.csv` | *Confusion matrix* 6 &times; 6 |
| `hasil/figures/` | Seluruh figur laporan |
| `hasil/dokumen/laporan/execution_log.txt` | Log eksekusi lengkap |

## D. Placeholder yang Tersisa

Satu placeholder tersisa: tautan repositori atau Google Colab pada Lampiran A. Seluruh data identitas penulis telah diisi pada halaman sampul.
