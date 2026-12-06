## Ringkasan Tahap 3 — Perancangan Aturan P2L/P2N

Tahap 3 bertujuan merancang **aturan refactoring Property-to-Label (P2L) dan Property-to-Node (P2N)** yang diterapkan setelah Neosemantics (n10s) menghasilkan Labeled Property Graph (LPG). Refactoring ini diharapkan membuat struktur graph lebih sesuai dengan kebutuhan query Cypher, tanpa menggantikan proses mapping RDF ke LPG yang sudah dilakukan n10s.

Fokus tahap ini adalah menentukan bagaimana transformasi dilakukan, kapan suatu property layak diubah, dan kapan property sebaiknya tetap dipertahankan.

## Dasar pendekatan P2L dan P2N

Berdasarkan pola, terdapat tiga pilihan representasi:

| Pendekatan | Penjelasan | Ilustrasi |
| --- | --- | --- |
| **P2L (Property-to-Label)** | Nilai property digunakan untuk memberi label/klasifikasi pada node asal. | Node dapat memiliki label `:Cat` dan `:Pet` berdasarkan klasifikasinya. |
| **P2N (Property-to-Node)** | Nilai atau konsep direpresentasikan sebagai node tersendiri, lalu dihubungkan dengan node asal melalui relationship. | `(Garfield)-[:HAS_CAT_SPECIES]->(CatIndividuals)` |
| **RETAIN** | Property tidak direfactor dan tetap disimpan sebagai atribut node. | `species: "cat"` tetap menjadi property. |

P2L sesuai ketika nilai property memang berperan sebagai klasifikasi. P2N sesuai ketika nilai merepresentasikan konsep yang perlu memiliki identitas dan ditelusuri sebagai node. Namun, tidak semua property harus diubah. Pilihan RETAIN tetap diperlukan untuk atribut yang lebih tepat disimpan sebagai property.

## Bagaimana aturan transformasi dirancang?

Rancangan dibuat agar **tidak bergantung pada nama kelas atau property khusus OBC-ONTO**. Peneliti memilih property dan metode transformasi melalui file konfigurasi `transform_config.json`; program kemudian menjalankan instruksi tersebut pada LPG.

Pertimbangan pemilihan yang dirumuskan adalah:

- **P2L:** dipertimbangkan untuk nilai kategorikal yang relatif stabil, variasinya terbatas, dan relevan sebagai klasifikasi dalam query.
- **P2N:** dipertimbangkan untuk nilai yang merepresentasikan konsep/entitas yang dapat digunakan kembali, memiliki atribut atau relasi, atau perlu ditelusuri sebagai node.
- **RETAIN:** dipilih untuk nilai numerik, tanggal, teks deskriptif, identifier, atau atribut lain yang tidak memperoleh manfaat jelas jika diubah menjadi label atau node.

Kriteria tersebut merupakan **heuristik rancangan implementasi**, bukan ambang atau aturan baku yang secara eksplisit ditetapkan oleh paper. Keputusan tetap perlu mempertimbangkan makna data dan kebutuhan query/CQ, bukan hanya frekuensi kemunculan atau tipe datanya.

## Bentuk implementasi

## Opsi alur penerapan P2L/P2N

Ada dua opsi alur yang perlu dibedakan:

**1. Berbasis konfigurasi — alur yang diterapkan saat ini**

Peneliti menganalisis kebutuhan berdasarkan struktur ontology dan kebutuhan query/CQ, memilih property serta metode P2L/P2N/RETAIN, lalu menuliskannya di `transform_config.json`. Program membaca konfigurasi tersebut dan menjalankan transformasi. Pendekatan ini sederhana dan memberi kendali keputusan kepada peneliti.

**2. Analisis dan rekomendasi — opsi pengembangan**

Program dapat dikembangkan untuk menganalisis metadata ontology/LPG dan kebutuhan query/CQ, kemudian menyajikan kandidat property beserta alasan dan rekomendasi P2L, P2N, atau RETAIN. Peneliti meninjau dan menyetujui rekomendasi; pilihannya kemudian menjadi konfigurasi untuk dieksekusi.

Opsi kedua belum diimplementasikan. Opsi tersebut membutuhkan modul analisis tambahan dan validasi semantik. Dengan demikian, prototipe saat ini adalah eksekutor transformasi berbasis konfigurasi, bukan sistem yang otomatis memilih transformasi terbaik.

Prototipe dibuat menggunakan Python melalui file `p2l_p2n_transformer.py`, dengan aturan transformasi dari `transform_config.json`.

Alur kerjanya:

1. Membaca LPG pada Neo4j dan konfigurasi koneksi.
2. Membaca daftar transformasi yang dipilih peneliti.
3. Menjalankan P2L atau P2N sesuai parameter konfigurasi.
4. Menyimpan perubahan ke graph dan menghasilkan ringkasan eksekusi.

### Flowchart proses eksekusi

![Flowchart](docs/images.png)

Flowchart ini menggambarkan alur prototipe saat ini: peneliti menentukan transformasi melalui konfigurasi, sedangkan program bertugas mengeksekusinya. Pada mode preview, program hanya memeriksa dan mencatat target; perubahan graph dilakukan pada mode apply.

Program menyediakan mode **preview** (`apply: false`) untuk memeriksa target tanpa mengubah graph dan mode **apply** (`apply: true`) untuk menerapkan transformasi. Property asli dipertahankan secara default agar nilai sumber tetap dapat ditelusuri.

Dalam versi awal, program memproses nilai scalar. Nilai list atau map dilewati. Program juga belum menganalisis makna property, memilih metode secara otomatis, atau membaca hasil deteksi entity dari CQ secara langsung. Pemilihan transformasi masih dilakukan oleh peneliti melalui konfigurasi.

## Hasil pemeriksaan kandidat pada OBC-ONTO

Pemeriksaan awal terhadap property OBC-ONTO menunjukkan bahwa transformasi harus dilakukan secara selektif. Beberapa property seperti `semester` dan `credit` merupakan atribut numerik; `description`, `condition`, dan `programMission` merupakan informasi deskriptif; sedangkan `label` digunakan pada beberapa jenis entitas. Untuk property-property tersebut, belum ditemukan alasan semantik dan kebutuhan query yang cukup untuk mengubahnya menjadi label atau node.

Hierarki subclass pada LearningOutcome juga sudah direpresentasikan oleh mapping n10s. Karena itu, P2L tambahan yang hanya mengulang label/hierarki yang sudah tersedia tidak diperlukan tanpa alasan khusus.

**Kesimpulan pemeriksaan kandidat:** property yang diperiksa sejauh ini lebih tepat dipertahankan sebagai property biasa (RETAIN). Keputusan ini bersifat sementara dan dapat ditinjau kembali apabila kebutuhan query/CQ memberikan alasan yang lebih kuat.

## Hasil uji teknis awal

Uji teknis dilakukan untuk memeriksa apakah prototipe dapat menjalankan transformasi sesuai konfigurasi. Uji ini belum dimaksudkan sebagai bukti bahwa property yang dipilih merupakan pemodelan semantik terbaik atau bahwa performa query meningkat.

### Uji P2L

P2L diuji pada property `ns0__nqfElement` dengan tiga nilai, yaitu “Authority & Responsibility”, “Knowledge”, dan “Working Skill”. Preview mendeteksi tiga node sasaran, kemudian mode apply melaporkan tiga node cocok diproses.

Uji ini menunjukkan bahwa mekanisme P2L dapat memproses target sesuai konfigurasi. Namun, karena node sumber sudah memiliki label yang berkaitan dengan konsep tersebut, uji ini merupakan pemeriksaan teknis eksekutor, bukan dasar untuk menyatakan bahwa P2L tambahan memang diperlukan pada model OBC-ONTO.

### Uji P2N

P2N diuji pada property `ns0__accreditationScope` milik dua individu `AccreditationOrganization`. Kedua individu memiliki nilai yang sama, yaitu “international”.

Hasil pemeriksaan setelah apply menunjukkan bahwa:

- Kedua node sumber tetap menyimpan property `ns0__accreditationScope`.
- Satu node nilai berlabel `AccreditationScope` dibuat untuk nilai “international”.
- Kedua node sumber terhubung ke node nilai yang sama melalui relationship `HAS_ACCREDITATION_SCOPE`.
- Dengan demikian, mekanisme P2N berhasil menggunakan kembali node nilai yang sama untuk dua sumber dengan nilai yang sama.

Uji tersebut mendukung keberhasilan teknis pembuatan/penggunaan kembali node dan relationship serta preservasi property sumber. Akan tetapi, ontology OBC-ONTO mendeklarasikan `accreditationScope` sebagai datatype property dan belum menunjukkan kelas `AccreditationScope` atau object property penghubung yang secara eksplisit menjadi dasar pemodelan tersebut. Karena itu, hasil ini **belum membuktikan bahwa pemodelan P2N tersebut merupakan keputusan semantik yang tepat untuk ontology OBC-ONTO**.

## Batasan dan interpretasi hasil

Beberapa hal perlu dibedakan agar kesimpulan penelitian tetap akurat:

- Prototipe saat ini mengotomasi **pelaksanaan transformasi yang sudah dipilih peneliti**, bukan analisis semantik atau pemilihan P2L/P2N secara otomatis.
- CQ dan hasil deteksi entity dapat menjadi dasar peneliti dalam memilih transformasi, tetapi integrasi otomatis dengan pekerjaan Gege belum menjadi bagian prototipe saat ini.
- OBC-ONTO merupakan dataset uji awal. Rancangan dibuat generik, tetapi kemampuan untuk berbagai ontology tetap perlu dibuktikan melalui pengujian pada ontology lain dan konstruksi RDF yang relevan.
- Keberhasilan uji teknis tidak sama dengan preservasi seluruh semantik ontology.
- Belum ada pengukuran yang membuktikan peningkatan waktu eksekusi query. Evaluasi performa perlu dilakukan terpisah dengan membandingkan query workload yang setara pada graph baseline dan graph hasil refactoring.

## Kesimpulan Tahap 3

Tahap 3 telah menghasilkan rancangan aturan P2L/P2N yang selektif dan prototipe Python berbasis konfigurasi. Pendekatan ini mempertahankan Neosemantics sebagai mekanisme mapping RDF ke LPG, kemudian menambahkan tahap refactoring yang dapat dijalankan berdasarkan pilihan peneliti.

Uji awal menunjukkan bahwa prototipe dapat menjalankan mekanisme dasar P2L dan P2N, termasuk membuat atau menggunakan kembali node nilai dan relationship pada P2N. Namun, uji tersebut masih bersifat teknis. Kesesuaian semantik transformasi, keamanan penerapan pada database salinan, generalisasi lintas ontology, serta dampak terhadap performa query masih perlu dievaluasi.

Dengan demikian, kontribusi yang sudah dapat dinyatakan pada tahap ini adalah **rancangan dan prototipe eksekutor P2L/P2N berbasis konfigurasi**, bukan sistem yang telah otomatis memilih transformasi terbaik atau terbukti meningkatkan performa query.

## 

Dokumentasi konfigurasi, kode, query verifikasi, hasil pemeriksaan kandidat, dan catatan uji teknis tersedia pada halaman induk Tahap 3 — Perancangan Aturan P2L/P2N.
