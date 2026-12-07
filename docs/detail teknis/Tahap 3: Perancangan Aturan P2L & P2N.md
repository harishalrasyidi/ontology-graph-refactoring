# Tahap 3: Perancangan Aturan P2L/P2N

## 1. Tujuan dan ruang lingkup

Tahap 3 merancang aturan umum Property-to-Label (P2L) dan Property-to-Node (P2N) yang diterapkan **setelah** Neosemantics (n10s) memetakan RDF/DEL Graph menjadi Labeled Property Graph (LPG). P2L/P2N merupakan tahap refactoring tambahan, bukan pengganti proses mapping RDF ke LPG.

Rancangan ditujukan agar tidak bergantung pada nama kelas, property, atau istilah khusus OBC-ONTO. OBC-ONTO digunakan sebagai dataset uji awal; generalisasi lintas ontology tetap perlu dibuktikan melalui pengujian tambahan.

Kontribusi implementasi pada tahap ini dibatasi pada **eksekutor transformasi berbasis konfigurasi**. Peneliti menentukan property, metode, dan parameter; program membaca konfigurasi dan menjalankan transformasi. Program belum menganalisis semantik secara otomatis, memberi rekomendasi, atau mengintegrasikan deteksi entitas dari CQ secara langsung.

## 2. Dasar pola refactoring

Paper Bu Ade membahas dua pola utama untuk mengubah representasi konsep/property agar pola query tertentu tidak selalu memerlukan filter WHERE.

| Pola | Makna | Bentuk LPG |
| --- | --- | --- |
| P2L | Nilai property digunakan untuk mengklasifikasikan node melalui label/kelas | Nilai klasifikasi menjadi label pada node asal |
| P2N | Nilai/konsep direifikasi menjadi individu/node tersendiri | Node asal dihubungkan ke node nilai melalui relationship |
| RETAIN | Tidak dilakukan refactoring | Property tetap disimpan sebagai atribut node |

### 2.1 Variasi P2L pada paper

1. **P2L berbasis EquivalentClass:** kelas didefinisikan dari nilai data property, misalnya klasifikasi Pet ketika species = "cat". Property sumber tetap ada; pencarian nilai tertentu masih dapat memerlukan filter jika label tidak dimanfaatkan.
2. **P2L berbasis SubClassOf:** kelas spesifik menjadi subclass dari kelas umum. Node dapat memiliki label spesifik dan umum sekaligus, misalnya :Cat:Pet, sehingga query dapat langsung menggunakan label.

### 2.2 P2N pada paper

P2N bukan sekadar mengubah setiap property menjadi node. Pola pada paper mereifikasi konsep/individu klasifikasi (misalnya CatIndividuals atau LionIndividuals) dan menambahkan object property penghubung (misalnya hasCatSpecies atau hasLionSpecies). Assertion relationship dinyatakan secara eksplisit; reasoner dapat menerapkan domain, range, subclass, dan axiom lain yang relevan.

Implikasi implementasi: identitas node nilai dan relationship penghubung harus dibentuk secara konsisten. Implementasi ini tidak mengklaim mereproduksi seluruh proses reasoning OWL pada paper.

## 3. Kriteria pemilihan transformasi

Kriteria berikut adalah **heuristik rancangan implementasi**, bukan ambang atau aturan baku yang secara eksplisit ditetapkan paper.

### P2L — Property-to-Label

Dipertimbangkan jika:

- Nilai bersifat kategorikal dan relatif stabil.
- Variasi nilainya terbatas dan tidak menyebabkan ledakan jumlah label.
- Kategori relevan sebagai klasifikasi dan sering digunakan dalam pola filter/query.
- Label yang dihasilkan tidak menduplikasi klasifikasi yang sudah tersedia dari mapping n10s tanpa manfaat tambahan.

### P2N — Property-to-Node

Dipertimbangkan jika:

- Nilai merepresentasikan konsep/entitas yang layak memiliki identitas tersendiri.
- Nilai dapat digunakan kembali oleh beberapa node sumber.
- Konsep berpotensi memiliki atribut atau relationship lain.
- Query membutuhkan traversal atau pengaitan antar-entitas melalui konsep tersebut.

### RETAIN — Property tetap

Dipilih jika:

- Nilai merupakan angka, tanggal, identifier, teks bebas/deskriptif, atau atribut sederhana.
- Nilai tidak memiliki identitas konsep yang jelas.
- Transformasi tidak memberikan manfaat query yang terukur.
- Metadata ontology dan kebutuhan CQ belum cukup untuk membenarkan perubahan.

Tidak ditetapkan threshold cardinality tetap. Frekuensi dan tipe data hanya fitur pendukung; makna data dan kebutuhan query/CQ tetap menjadi pertimbangan utama.

## 4. Prinsip desain implementasi

1. **Ontology-agnostic:** bekerja dari pola LPG dan metadata yang tersedia, bukan daftar nama OBC tertentu.
2. **Konfigurasi eksplisit:** peneliti memilih property, metode, dan parameter sebelum eksekusi.
3. **Preservasi:** URI, nilai asli, tipe data, dan asal property tetap dapat ditelusuri.
4. **Selektif:** hanya property yang tercantum dalam konfigurasi yang diproses.
5. **Tidak memaksakan transformasi:** property yang tidak memenuhi kriteria tetap menjadi property biasa.
6. **Mode preview:** target dapat diperiksa tanpa menulis perubahan.
7. **Mode apply:** perubahan ditulis ke graph sesuai konfigurasi; pengujian sebaiknya dilakukan pada database salinan.

### 4.1 Dua opsi alur

**Alur berbasis konfigurasi — diterapkan saat ini**

Peneliti menganalisis struktur ontology dan kebutuhan query/CQ, memilih property serta metode P2L/P2N/RETAIN, lalu menuliskan transformasi ke transform_config.json. Program membaca konfigurasi dan mengeksekusi instruksi tersebut.

**Alur analisis dan rekomendasi — opsi pengembangan**

Program dapat dikembangkan untuk menganalisis metadata ontology/LPG dan kebutuhan query/CQ, lalu menyajikan kandidat beserta alasan rekomendasi P2L, P2N, atau RETAIN. Peneliti meninjau dan menyetujui kandidat sebelum menjadi konfigurasi eksekusi.

Opsi kedua belum diimplementasikan dan memerlukan modul analisis serta validasi semantik. Prototipe saat ini bukan sistem yang otomatis memilih transformasi terbaik.

## 5. Arsitektur dan alur eksekutor

Prototipe menggunakan Python:

- p2l_p2n_transformer.py — program eksekutor.
- transform_config.json — daftar transformasi dan parameternya.
- .env — kredensial koneksi Neo4j (NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD).

Alur:

1. Memuat konfigurasi koneksi dari environment dan menghubungkan program ke Neo4j.
2. Membaca dan memvalidasi konfigurasi transformasi.
3. Mengambil node yang memiliki property target beserta identitas dan nilainya.
4. Menjalankan P2L atau P2N sesuai konfigurasi.
5. Menulis perubahan dalam batch ketika mode APPLY aktif.
6. Menghasilkan ringkasan eksekusi.

Property asli dipertahankan secara default.

### 5.1 Format konfigurasi

| Field | Fungsi |
| --- | --- |
| neo4j.database | Database Neo4j target |
| apply | false untuk preview; true untuk menerapkan perubahan |
| batch_size | Jumlah node yang diproses per batch |
| transformations | Daftar aturan transformasi |

Setiap transformasi menentukan method (P2L atau P2N) dan property_key. match_labels dapat membatasi node pemilik yang diproses.

### 5.2 Parameter P2L

- value_to_label: pemetaan nilai property ke label Neo4j.
- Nilai yang tidak memiliki pasangan mapping tidak ditransformasikan.
- Label ditambahkan pada node pemilik.
- Property sumber dipertahankan.

### 5.3 Parameter P2N

- property_uri: identitas URI property sumber; property_key digunakan sebagai kunci property LPG.
- node_label: label node nilai.
- value_property: property untuk menyimpan nilai pada node nilai.
- relationship_type: tipe relationship penghubung.
- relationship_direction: OUTGOING atau INCOMING (default OUTGOING).
- refactor_key: identitas deterministik yang dibentuk dari identitas property dan nilai bertipe. Program menggunakan MERGE untuk membuat atau menggunakan kembali node nilai dan relationship.

### 5.4 Batas versi awal

- Hanya property yang tercantum pada transformations yang diproses.
- Property yang tidak tercantum tetap tidak berubah.
- Property sumber tidak dihapus.
- Nilai scalar didukung; nilai list atau map dilewati.
- P2L mencocokkan nilai melalui representasi string; identitas P2N membedakan tipe nilai.
- Preview menghitung node yang memiliki property target, tetapi belum menampilkan rincian hasil per nilai.
- Kredensial tidak disimpan dalam file konfigurasi; program membacanya dari .env.

## 6. Analisis kandidat awal pada OBC-ONTO

Pemeriksaan awal tidak menunjukkan alasan untuk mentransformasikan seluruh property. Kandidat dinilai menggunakan metadata ontology dan kemungkinan kebutuhan query, bukan hanya frekuensi kemunculan.

| Property / struktur | Keputusan sementara | Alasan |
| --- | --- | --- |
| semester | RETAIN | DatatypeProperty integer; belum ada dasar untuk menjadikannya label |
| credit | RETAIN | Atribut numerik |
| action | RETAIN sementara | Frasa tindakan; domain saja tidak membuktikan nilai perlu menjadi node |
| label | RETAIN | String lintas beberapa jenis entitas; domain berupa union class |
| description, description_eng, condition | RETAIN | Teks deskriptif/kondisi |
| courseName | RETAIN | Nama sebagai atribut |
| curriculumStartDate | RETAIN | Atribut temporal |
| programVision, programMission | RETAIN | Teks deskriptif |
| organizationWebsite | RETAIN | URL sebagai atribut |

Hierarki LearningOutcome telah memiliki subclass CourseLearningOutcome, ProgramLearningOutcome, dan SubProgramLearningOutcome yang direpresentasikan oleh n10s. P2L tambahan yang hanya mengulang label/hierarki tersebut tidak diperlukan tanpa alasan query yang jelas.

Catatan kualitas data: ns0__totalCredit ditemukan dalam dua representasi, string "144" dan integer 144. Ini merupakan inkonsistensi tipe yang lebih tepat ditangani melalui preprocessing/normalisasi, bukan alasan P2L/P2N.

### 6.1 Implikasi bagi algoritma generik

- Pisahkan node instance/ABox dari metadata TBox/RBox seperti owl__Class, owl__DatatypeProperty, dan owl__ObjectProperty sebelum membuat profil kandidat.
- Gunakan domain, range, datatype, subclass, dan ekspresi kelas sebagai bukti semantik; cardinality hanya fitur pendukung.
- Jangan menganggap integer otomatis cocok untuk P2L atau nilai berulang otomatis cocok untuk P2N.
- Jangan mengulang hierarki subclass yang sudah direpresentasikan n10s tanpa manfaat query yang jelas.
- CQ dapat mengubah prioritas kandidat, tetapi keputusan tetap membutuhkan identitas dan makna semantik yang jelas.

## 7. Uji teknis P2L

Property ns0__nqfElement dipilih untuk menguji mekanisme penambahan label. Tiga node memiliki nilai Authority & Responsibility, Knowledge, dan Working Skill. Ketiga node sudah memiliki label kelas yang berkaitan dengan nilai tersebut. Karena itu, pemilihan ini merupakan **uji teknis executor**, bukan bukti bahwa P2L tambahan diperlukan secara semantik atau meningkatkan performa query.

### 7.1 Konfigurasi preview

```json
{
  "neo4j": { "database": "neo4j" },
  "apply": false,
  "batch_size": 500,
  "transformations": [
    {
      "method": "P2L",
      "property_key": "ns0__nqfElement",
      "match_labels": [],
      "value_to_label": {
        "Authority & Responsibility": "NQFAuthorityResponsibility",
        "Knowledge": "NQFKnowledge",
        "Working Skill": "NQFWorkingSkill"
      }
    }
  ]
}
```

Preview berhasil: koneksi Neo4j berhasil, konfigurasi P2L dibaca, tiga node dengan property target ditemukan, dan graph tidak berubah karena apply = false.

### 7.2 Hasil APPLY dan verifikasi graph

Mode APPLY melaporkan:

```json
{
  "rows_read": 3,
  "matched_nodes": 3,
  "unmatched_nodes": 0,
  "relationships_merged": 0
}
```

Query verifikasi setelah APPLY menunjukkan:

| Nilai ns0__nqfElement | Label tambahan | Property asli |
| --- | --- | --- |
| Authority & Responsibility | NQFAuthorityResponsibility | Tetap ada |
| Knowledge | NQFKnowledge | Tetap ada |
| Working Skill | NQFWorkingSkill | Tetap ada |

Ketiga node memperoleh label sesuai konfigurasi; label kelas n10s yang sudah ada tetap tersedia; nilai property asli tidak berubah.

**Kesimpulan uji P2L:** preview, APPLY, penambahan label, dan preservasi property sumber berhasil diverifikasi pada tiga node. Uji ini membuktikan mekanisme eksekutor, bukan kualitas semantik label tambahan atau peningkatan performa.

## 8. Uji teknis P2N

Property ns0__accreditationScope diuji pada dua individu AccreditationOrganization:

- AACSB — international
- ABET — international

Kedua node memiliki nilai yang sama sehingga cocok untuk menguji reuse satu value node. Namun, sumber ontology mendeklarasikan accreditationScope sebagai owl:DatatypeProperty; belum ditemukan class AccreditationScope atau object property penghubung khusus. Oleh karena itu, pengujian ini **hanya uji teknis**, bukan keputusan semantik final untuk OBC-ONTO.

### 8.1 Konfigurasi uji

```json
{
  "neo4j": { "database": "neo4j" },
  "apply": true,
  "batch_size": 500,
  "transformations": [
    {
      "method": "P2N",
      "property_key": "ns0__accreditationScope",
      "property_uri": "http://www.semanticweb.org/ami/ontologies/2024/0/OBC#accreditationScope",
      "match_labels": ["ns0__AccreditationOrganization"],
      "node_label": "AccreditationScope",
      "value_property": "value",
      "relationship_type": "HAS_ACCREDITATION_SCOPE",
      "relationship_direction": "OUTGOING"
    }
  ]
}
```

Sebelum APPLY, preview mendeteksi dua node target dan tidak mengubah graph.

### 8.2 Hasil verifikasi setelah APPLY

Hasil pemeriksaan graph:

1. AACSB dan ABET tetap menyimpan property sumber ns0__accreditationScope = "international".
2. Satu node AccreditationScope terbentuk dengan value = "international".
3. Node nilai menyimpan source_property, source_property_uri, dan refactor_key deterministik.
4. Dua relationship HAS_ACCREDITATION_SCOPE mengarah dari node sumber ke node nilai yang sama.
5. Agregasi menghasilkan sourceNodeCount = 2 dan valueNodeCount = 1.

```
(AACSB)-[:HAS_ACCREDITATION_SCOPE]->(:AccreditationScope {
  value: "international"
})

(ABET)-[:HAS_ACCREDITATION_SCOPE]->(:AccreditationScope {
  value: "international"
})
```

**Kesimpulan uji P2N:** mekanisme membuat/menggunakan kembali value node, membuat relationship, dan mempertahankan property sumber berhasil diverifikasi. Hasil ini tidak membuktikan bahwa AccreditationScope merupakan pemodelan semantik yang tepat menurut ontology OBC atau meningkatkan performa query.

### 8.3 Catatan keselamatan dan batas verifikasi

Pengujian APPLY menggunakan database bernama neo4j. Belum ada konfirmasi apakah database tersebut merupakan salinan khusus pengujian atau database utama. Karena APPLY menulis ke graph, hasil harus diperlakukan sebagai perubahan pada database yang dikonfigurasi. Pengujian lanjutan sebaiknya dilakukan pada database salinan/backup yang telah diverifikasi.

Pemeriksaan agregat property juga menampilkan satu node ns0__AccreditationOrganization lain dengan nilai property null; identitas node tersebut belum diperiksa. Temuan ini tidak mengubah hasil bahwa AACSB dan ABET memiliki nilai international dan terhubung ke value node yang sama.

## 9. Batasan implementasi dan evaluasi

- Program mengeksekusi transformasi yang dipilih peneliti; tidak memilih property atau metode secara otomatis.
- CQ dapat digunakan peneliti untuk menentukan prioritas, tetapi analisis CQ dan hasil deteksi entitas belum terintegrasi langsung ke program.
- Generalisasi lintas ontology belum dibuktikan hanya dengan satu dataset OBC-ONTO.
- Nilai list/map belum didukung pada versi awal.
- Keberhasilan teknis P2L/P2N tidak sama dengan validasi semantik ontology.
- Belum ada benchmark yang membuktikan peningkatan waktu eksekusi query.
- Evaluasi performa perlu dilakukan terpisah dengan workload Cypher yang setara pada graph baseline dan graph hasil refactoring.
- Keamanan pembacaan hasil query dan penulisan batch perlu diuji pada skala lebih besar dan pada database salinan.

## 10. Kesimpulan Tahap 3

Tahap 3 menghasilkan rancangan selektif P2L/P2N dan prototipe eksekutor Python berbasis konfigurasi. P2L berhasil menambahkan label berdasarkan mapping konfigurasi pada tiga node dan mempertahankan property asli. P2N berhasil membuat/menggunakan kembali satu value node untuk dua node sumber dan membentuk relationship, sambil mempertahankan property sumber.

Hasil tersebut merupakan validasi teknis mekanisme executor. Belum dapat disimpulkan bahwa transformasi uji merupakan pemodelan semantik terbaik untuk OBC-ONTO, bahwa sistem mampu memilih transformasi secara otomatis, atau bahwa performa query meningkat.

**Kontribusi yang dapat dinyatakan saat ini:** rancangan dan prototipe eksekutor P2L/P2N berbasis konfigurasi yang selektif dan dirancang ontology-agnostic. Analisis otomatis, rekomendasi berbasis CQ, validasi semantik lebih lanjut, pengujian lintas ontology, serta benchmark performa merupakan pekerjaan lanjutan.
