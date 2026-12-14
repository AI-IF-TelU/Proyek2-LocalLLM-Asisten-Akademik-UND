# Perbandingan Sebelum vs Sesudah Fine-Tuning (Ollama)

| Metrik | und-base | und-akademik |
|---|---|---|
| Skor kata kunci rata-rata | 8.2% | 57.7% |
| Jawaban benar penuh | 5.6% | 49.3% |
| Rata-rata waktu jawab (detik) | 4.23 | 3.05 |

## Skor per kategori

| Kategori | und-base | und-akademik |
|---|---|---|
| Beasiswa | 0% | 67% |
| Beban Studi (SKS) | 0% | 33% |
| Cuti & Status | 0% | 40% |
| Di luar domain | 0% | 67% |
| Etika & Sanksi | 0% | 60% |
| KRS & Registrasi | 10% | 40% |
| Kehadiran & Ujian | 29% | 93% |
| Keuangan (UKT) | 0% | 75% |
| Layanan Akademik | 12% | 62% |
| MBKM & Magang | 0% | 100% |
| Masa Studi & DO | 0% | 70% |
| Penilaian & IPK | 21% | 43% |
| Skripsi & Sidang | 0% | 30% |
| Tidak diatur | 33% | 67% |
| Wisuda & Kelulusan | 8% | 50% |

## Contoh jawaban

**Q:** Kapan periode pengisian KRS dibuka dan berapa lama?  
*Kunci:* 14 hari, 7 hari

- **und-base** (skor 0.00): Periode pengisian Kartu Rekening Siswa (KRS) di Universitas Nusantara Digital biasanya dimulai pada bulan Desember setiap tahun, sekitar 15-20 Desember. Periode ini umumnya berlangsung selama beberapa minggu, mulai dari 15 hingga 31 Desember.  Namun, untuk informasi yang tepat dan akurat, sebaiknya kamu menghubungi Divisi Administrasi Akademik atau Biro Administrasi Akademik dan Kemahasiswaan (BAAK) di Universitas Nusantara Digital langsung. Mereka akan memberikan informasi terkini tentang periode pengisian KRS yang tepat untuk tahun ini.  Jika kamu mengalami kesulitan dalam memahami peraturan atau memiliki pertanyaan lain, jangan ragu untuk bertanya kepada mereka.
- **und-akademik** (skor 0.00): Pengisian KRS dilakukan secara daring melalui SIAKAD pada semester sebelumnya. Mahasiswa yang tidak melakukan pengisian KRS dengan benar dapat diberhentikan dari kuliah (drop out). (Rujukan: Peraturan Akademik UND Pasal 2)

**Q:** Apa yang terjadi kalau saya terlambat mengisi KRS?  
*Kunci:* 5 hari kerja, 100.000

- **und-base** (skor 0.00): Jika Anda terlambat mengisi KRS (Kartu Rangka Studi), berikut ini beberapa hal yang mungkin bisa Anda lakukan:  1. **Tentukan Alasan**: Pertama-tama, jelaskan alasan kenapa Anda tidak dapat segera mengisi KRS tersebut. Biasanya, alasan umum adalah keadaan sakit atau kegiatan lain yang membatasi waktu Anda.  2. **Konsultasikan Dengan Guru**: Jika ada guru yang bisa membantu, seperti guru mata kuliah atau guru kelas, mintalah bantuan mereka untuk mengisi KRS tersebut.  3. **Jangan Lupa Mengisi KRS**: Meskipun terlambat, jangan lupa mengisi KRS tersebut. Ini adalah tugas penting bagi Anda sebagai mahasiswa dan merupakan bagian dari proses administrasi akademik.  4. **Konsultasikan Dengan BAAK**: Jika Anda merasa tidak nyaman dengan alasan yang Anda berikan atau jika ada masalah lain, minta bantuan kepada Biro Administrasi Akademik dan Kemahasiswaan (BAAK) Universitas Nusantara Digital.  5
- **und-akademik** (skor 0.00): Mahasiswa yang terlambat mengisi KRS tidak dapat mengambil mata kuliah tersebut. Jika terlambat lebih dari 15 menit akhir waktu pengisian, mahasiswa tidak dianggap telah mengisi KRS. (Rujukan: Peraturan Akademik UND Pasal 2)

**Q:** Apakah KRS harus disetujui dosen wali?  
*Kunci:* dosen wali, 3 hari

- **und-base** (skor 0.50): Tentu saja, KRS (Kerjasama Riset Sosial) adalah persyaratan penting untuk memastikan bahwa karya penelitian Anda relevan dan berhubungan dengan kegiatan akademik Anda. Dalam hal ini, setuju atau tidaknya dosen wali akan sangat dipengaruhi oleh beberapa faktor:  1. Kualitas Penelitian: Jika hasil dari kerjasama tersebut memiliki nilai ilmiah tinggi dan relevan dengan bidang studi Anda, maka dosen wali mungkin akan setujui.  2. Pengaruh Terhadap Studi Anda: Apakah kerjasama ini mempengaruhi atau membantu dalam penelitian Anda? Jika jawabannya positif, dosen mungkin akan setuju.  3. Kepentingan Peneliti: Dalam hal ini, dosen wali harus menilai apakah kerjasama tersebut memiliki nilai penting bagi studi Anda dan bidang studi yang Anda geluti.  4. Keberhasilan Kerjasama: Jika hasil dari kerjasama tersebut sangat baik dan membantu dalam penelitian Anda, maka dosen mungkin akan setuju.  5. Kep
- **und-akademik** (skor 0.50): Ya. KRS baru sah setelah disetujui dosen wali (pembimbing skripsi jika ada) pada SIAKAD. Segera hubungi dosen wali Anda jika belum disetujui.

**Q:** Bolehkah saya mengubah KRS setelah perkuliahan dimulai?  
*Kunci:* minggu kedua, 2 mata kuliah

- **und-base** (skor 0.00): Maaf, tetapi Anda tidak dapat mengubah Kursus Rendah Siswa (KRS) setelah perkuliahan dimulai. Untuk informasi lebih lanjut tentang proses ini, silakan hubungi Biro Administrasi Akademik dan Kemahasiswaan (BAAK) di kampus Anda.
- **und-akademik** (skor 0.50): Perubahan KRS (tambah, batal, atau ganti mata kuliah) hanya dapat dilakukan pada masa add/drop, yaitu minggu kedua perkuliahan dengan persetujuan dosen wali. (Rujukan: Peraturan Akademik UND Pasal 24)

**Q:** Apa akibatnya jika saya tidak registrasi ulang?  
*Kunci:* 2 semester, mengundurkan diri

- **und-base** (skor 0.00): Jika Anda tidak melakukan registrasi ulang sesuai peraturan UND, berikut beberapa dampak yang bisa terjadi:  1. **Tidak Memperoleh Kode Rekening**: Untuk mengakses sistem administrasi akademik dan memulai proses pembayaran atau transaksi lainnya, Anda memerlukan kode rekening.  2. **Keterbatasan Akses Informasi Akademik**: Jika tidak melakukan registrasi ulang, Anda mungkin tidak dapat mengakses informasi akademik seperti laporan nilai, buku tugas, dan data pribadi lainnya yang penting untuk keberhasilan studi Anda.  3. **Tidak Memperoleh Hak Akses Ke Layanan**: Jika Anda tidak melakukan registrasi ulang, Anda mungkin tidak dapat mengakses layanan seperti konsultasi dengan dosen atau fasilitas lain yang disediakan oleh UND.  4. **Keterbatasan Pemenuhan Rekomendasi**: Untuk mendapatkan rekomendasi dari dosen dalam proses penilaian akademik, Anda memerlukan kode rekening dan informasi pribadi yang telah diakses melal
- **und-akademik** (skor 1.00): Registrasi ulang wajib dilakukan setiap semester dengan membayar UKT sesuai kalender akademik. Mahasiswa yang tidak melakukan registrasi ulang 2 semester berturut tiga tanpa izin cuti dinyatakan mengundurkan diri. (Rujukan: Peraturan Akademik UND Pasal 5)

**Q:** Berapa SKS maksimal yang boleh saya ambil per semester?  
*Kunci:* 24 sks, 3,50

- **und-base** (skor 0.00): Untuk informasi lebih lanjut tentang sks maksimum yang dapat Anda ambil dalam satu semester, silakan berkonsultasikan dengan dosen atau kampus Anda. Namun, umumnya untuk mahasiswa baru, sks maksimal yang bisa Anda ambil adalah 12 SKS per semester.
- **und-akademik** (skor 0.00): Pada semester 1 dan 2, mahasiswa mengambil paket必修 (core) yang sudah ditentukan oleh program studi, sehingga tidak boleh mengisi SKS sendiri. Pada semester 3 dan seterusnya, mahasiswa memilih paling banyak 15 SKS dari daftar electives yang telah ditetapkan oleh program studi. (Rujukan: Peraturan Akademik UND Pasal 9)

**Q:** IPS saya 3,2, boleh ambil berapa SKS semester depan?  
*Kunci:* 22 sks

- **und-base** (skor 0.00): Maaf, sebagai asisten AI, saya tidak memiliki akses ke data pribadi atau informasi khusus seperti skor akademik Anda. Untuk mendapatkan informasi tentang jumlah SKS yang dapat Anda ambil di semester depan, sebaiknya hubungi Biro Administrasi Akademik dan Kemahasiswaan (BAAK) Universitas Nusantara Digital untuk mendapatkan bantuan langsung.
- **und-akademik** (skor 1.00): Untuk IPS 3,00-3,49, beban maksimum semester 5 adalah 22 SKS. Beban 24 SKS hanya untuk mahasiswa dengan IPS minimal 3,50. (Rujukan: Peraturan Akademik UND Pasal 8)

**Q:** Kalau IPS saya di bawah 2,00, boleh ambil berapa SKS?  
*Kunci:* 15 sks

- **und-base** (skor 0.00): Maaf, tapi untuk pertanyaan seperti itu kami tidak bisa memberikan jawaban secara spesifik karena peraturan akademik UND dapat berubah-ubah tergantung pada kebijakan universitas. Kami sarankan Anda menghubungi Biro Administrasi Akademik dan Kemahasiswaan (BAAK) untuk mendapatkan informasi yang paling tepat dan akurat tentang sks yang bisa diambil dengan IPS di bawah 2,00.
- **und-akademik** (skor 0.00): Untuk IPS 2,00-2,49, beban maksimum semester next adalah 21 SKS. Beban 22 SKS hanya untuk mahasiswa dengan IPS minimal 2,50. (Rujukan: Peraturan Akademik UND Pasal 8)
